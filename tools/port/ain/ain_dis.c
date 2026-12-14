// SPDX-License-Identifier: GPL-2.0-or-later
// ain_dis <file.ain> <command> [args]
//   f <fno|name>     : disassembles a function (names resolved, text in UTF-8)
//   l <substring>    : lists the functions whose name contains the substring (UTF-8)
//   s <strno>        : who pushes string number strno (S_PUSH)
//   c <fno>          : who calls function fno (CALLFUNC/CALLMETHOD/FT_ASSIGNS/PUSH fno before DG_*)
//   g <gno|name>     : who reads/writes global gno
//   m <msgno>        : who uses message number msgno
//   a <hex address>  : the function that contains the address
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "system4.h"
#include "system4/ain.h"
#include "system4/dasm.h"
#include "system4/instructions.h"
#include "system4/string.h"
#include "system4/utfsjis.h"

static struct ain *ain;
static char *u(const char *s) { return s ? sjis2utf(s, strlen(s)) : strdup("(null)"); }
static const char *fname(int f) { static char buf[4][512]; static int k; k = (k+1)&3;
	if (f < 0 || f >= ain->nr_functions) { snprintf(buf[k], 512, "?%d", f); return buf[k]; }
	char *x = u(ain->functions[f].name); snprintf(buf[k], 512, "%s", x); free(x); return buf[k]; }

static int find_func(const char *arg) {
	char *end; long n = strtol(arg, &end, 10);
	if (*end == 0) return (int)n;
	for (int i = 0; i < ain->nr_functions; i++) { if (!strcmp(fname(i), arg)) return i; }
	return -1;
}

static void print_instr(struct dasm *d, int fno) {
	const struct instruction *in = dasm_instruction(d);
	printf("  %08X  %-22s", dasm_addr(d), in->name);
	for (int i = 0; i < in->nr_args; i++) {
		int32_t a = dasm_arg(d, i);
		int t = dasm_arg_type(d, i);
		switch (t) {
		case T_FLOAT: { union { int32_t i; float f; } v = { .i = a }; printf(" %g", v.f); break; }
		case T_FUNC: printf(" [%d %s]", a, fname(a)); break;
		case T_STRING: if (a >= 0 && a < ain->nr_strings) { char *x = u(ain->strings[a]->text); printf(" s%d\"%s\"", a, x); free(x); } else printf(" s%d?", a); break;
		case T_MSG: if (a >= 0 && a < ain->nr_messages) { char *x = u(ain->messages[a]->text); printf(" m%d\"%s\"", a, x); free(x); } else printf(" m%d?", a); break;
		case T_LOCAL: if (fno >= 0 && fno < ain->nr_functions && a >= 0 && a < ain->functions[fno].nr_vars) { char *x = u(ain->functions[fno].vars[a].name); printf(" L%d<%s>", a, x); free(x); } else printf(" L%d", a); break;
		case T_GLOBAL: if (a >= 0 && a < ain->nr_globals) { char *x = u(ain->globals[a].name); printf(" G%d<%s>", a, x); free(x); } else printf(" G%d", a); break;
		case T_STRUCT: if (a >= 0 && a < ain->nr_structures) { char *x = u(ain->structures[a].name); printf(" S%d<%s>", a, x); free(x); } else printf(" S%d", a); break;
		case T_HLL: if (a >= 0 && a < ain->nr_libraries) { char *x = u(ain->libraries[a].name); printf(" lib%d<%s>", a, x); free(x); } else printf(" lib%d", a); break;
		case T_HLLFUNC: { int lib = dasm_arg(d, 0); if (lib >= 0 && lib < ain->nr_libraries && a >= 0 && a < ain->libraries[lib].nr_functions) { char *x = u(ain->libraries[lib].functions[a].name); printf(" %d<%s>", a, x); free(x); } else printf(" %d", a); break; }
		case T_SYSCALL: printf(" sys%d<%s>", a, (a >= 0 && a < NR_SYSCALLS && syscalls[a].name) ? syscalls[a].name : "?"); break;
		case T_DLG: printf(" dlg%d", a); break;
		case T_SWITCH: printf(" sw%d", a); if (a >= 0 && a < ain->nr_switches) { struct ain_switch *sw = &ain->switches[a]; printf("{type=%d def=%X", sw->case_type, sw->default_address); for (int c = 0; c < sw->nr_cases; c++) { if (sw->case_type == AIN_SWITCH_STRING && sw->cases[c].value >= 0 && sw->cases[c].value < ain->nr_strings) { char *x = u(ain->strings[sw->cases[c].value]->text); printf(" \"%s\"->%X", x, sw->cases[c].address); free(x);} else printf(" %d->%X", sw->cases[c].value, sw->cases[c].address); } printf("}"); } break;
		case T_ADDR: printf(" ->%X", a); break;
		default: printf(" %d", a); break;
		}
	}
	printf("\n");
}

int main(int argc, char **argv) {
	if (argc < 4) { fprintf(stderr, "usage\n"); return 1; }
	int err; ain = ain_open(argv[1], &err);
	if (!ain) { fprintf(stderr, "ain_open: %d\n", err); return 1; }
	const char *cmd = argv[2];
	struct dasm *d = dasm_open(ain);
	if (!strcmp(cmd, "l")) {
		for (int i = 0; i < ain->nr_functions; i++) if (strstr(fname(i), argv[3])) printf("%d\t%X\t%s\n", i, ain->functions[i].address, fname(i));
		return 0;
	}
	if (!strcmp(cmd, "f")) {
		for (int k = 3; k < argc; k++) {
			int fno = find_func(argv[k]);
			if (fno < 0 || fno >= ain->nr_functions) { printf("function not found: %s\n", argv[k]); continue; }
			struct ain_function *f = &ain->functions[fno];
			printf("== %d %s @%X args=%d vars=%d\n", fno, fname(fno), f->address, f->nr_args, f->nr_vars);
			for (int v = 0; v < f->nr_vars; v++) { char *t = ain_strtype_d(ain, &f->vars[v].type); char *x = u(f->vars[v].name); char *tt = u(t); printf("   var %d %s %s\n", v, tt, x); free(x); free(tt); free(t);}
			dasm_jump(d, f->address - 6);
			for (; !dasm_eof(d); dasm_next(d)) {
				int op = dasm_opcode(d);
				if (op == ENDFUNC && dasm_arg(d, 0) == fno) { print_instr(d, fno); break; }
				print_instr(d, fno);
				if (op == EOF) break;
			}
		}
		return 0;
	}
	if (!strcmp(cmd, "s") || !strcmp(cmd, "c") || !strcmp(cmd, "g") || !strcmp(cmd, "m")) {
		int target = !strcmp(cmd, "c") ? find_func(argv[3]) : atoi(argv[3]);
		if (!strcmp(cmd, "g")) { char *end; long n = strtol(argv[3], &end, 10); if (*end) { target = -1; for (int i = 0; i < ain->nr_globals; i++) { char *x = u(ain->globals[i].name); if (!strcmp(x, argv[3])) target = i; free(x);} } else target = n; printf("global %d\n", target); }
		for (; !dasm_eof(d); dasm_next(d)) {
			const struct instruction *in = dasm_instruction(d);
			for (int i = 0; i < in->nr_args; i++) {
				int t = dasm_arg_type(d, i);
				int want = !strcmp(cmd, "s") ? T_STRING : !strcmp(cmd, "c") ? T_FUNC : !strcmp(cmd, "g") ? T_GLOBAL : T_MSG;
				if (t == want && dasm_arg(d, i) == target) {
					printf("%d %s : ", dasm_function(d), fname(dasm_function(d)));
					print_instr(d, dasm_function(d));
				}
			}
			// PUSH <fno> used for delegates / function pointers
			if (!strcmp(cmd, "c") && dasm_opcode(d) == PUSH && dasm_arg(d, 0) == target) {
				int nx = dasm_peek(d);
				if (nx == DG_SET || nx == DG_ADD || nx == DG_NEW_FROM_METHOD || nx == FT_ASSIGNS || nx == DG_CALLBEGIN || nx == DG_ASSIGN || nx == DG_PLUSA || nx == DG_MINUSA || nx == DG_ERASE || nx == DG_EXIST) {
					printf("%d %s : (PUSH fno before %s) ", dasm_function(d), fname(dasm_function(d)), instructions[nx].name);
					print_instr(d, dasm_function(d));
				}
			}
		}
		return 0;
	}
	if (!strcmp(cmd, "a")) {
		uint32_t addr = strtoul(argv[3], NULL, 16);
		int best = -1; uint32_t ba = 0;
		for (int i = 0; i < ain->nr_functions; i++) if (ain->functions[i].address <= addr && ain->functions[i].address >= ba) { ba = ain->functions[i].address; best = i; }
		printf("%d %s @%X\n", best, fname(best), ba);
		return 0;
	}
	return 0;
}
