// SPDX-License-Identifier: GPL-2.0-or-later
// ain_xref <file.ain> <msg_no>: the function that contains the message, and the calls/jumps to that function
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "system4.h"
#include "system4/ain.h"
#include "system4/dasm.h"
#include "system4/instructions.h"
#include "system4/string.h"
#include "system4/utfsjis.h"
static const char *fname(struct ain *ain, int f) { return (f >= 0 && f < ain->nr_functions) ? ain->functions[f].name : "?"; }
int main(int argc, char **argv) {
	int err; struct ain *ain = ain_open(argv[1], &err);
	if (!ain) { fprintf(stderr, "ain_open: %d\n", err); return 1; }
	int target_msg = atoi(argv[2]);
	int target_fn = -1;
	struct dasm *d = dasm_open(ain);
	for (; !dasm_eof(d); dasm_next(d)) {
		if (dasm_opcode(d) == _MSG && dasm_arg(d, 0) == target_msg) {
			target_fn = dasm_function(d);
			printf("MSG %d in function %d %s (address 0x%X)\n", target_msg, target_fn, fname(ain, target_fn), dasm_addr(d));
			break;
		}
	}
	if (target_fn < 0) { printf("message not found\n"); return 0; }
	// who calls this function? (CALLFUNC/CALLMETHOD arg0 = fno; SJUMP/CALLONJUMP by scenario name)
	dasm_jump(d, 0);
	for (; !dasm_eof(d); dasm_next(d)) {
		int op = dasm_opcode(d);
		if ((op == CALLFUNC || op == CALLMETHOD || op == FT_ASSIGNS || op == PUSH) && dasm_nr_args(d) > 0 && dasm_arg(d, 0) == target_fn && op != PUSH)
			printf("  call %s from %d %s (0x%X)\n", dasm_instruction(d)->name, dasm_function(d), fname(ain, dasm_function(d)), dasm_addr(d));
		if (op == S_PUSH && dasm_arg(d, 0) >= 0 && dasm_arg(d, 0) < ain->nr_strings) {
			const char *s = ain->strings[dasm_arg(d, 0)]->text;
			if (!strcmp(s, ain->functions[target_fn].name))
				printf("  name pushed (scenario jump?) from %d %s (0x%X)\n", dasm_function(d), fname(ain, dasm_function(d)), dasm_addr(d));
		}
	}
	return 0;
}
