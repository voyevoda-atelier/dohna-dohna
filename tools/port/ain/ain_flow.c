// SPDX-License-Identifier: GPL-2.0-or-later
// ain_flow <file.ain>: walks the whole code once and writes, one per line,
// the instructions needed to rebuild the text boxes:
//   F <fno>            start of a function (FUNC)
//   M <msgno>          MSG
//   C <fno> <name>     CALLFUNC (name in UTF-8)
//   S <strno>          S_PUSH
// Read-only. Build: see ../build-tools.sh.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "system4.h"
#include "system4/ain.h"
#include "system4/dasm.h"
#include "system4/instructions.h"
#include "system4/utfsjis.h"

int main(int argc, char **argv) {
	if (argc < 2) { fprintf(stderr, "usage: ain_flow <ain>\n"); return 1; }
	int err; struct ain *ain = ain_open(argv[1], &err);
	if (!ain) { fprintf(stderr, "ain_open: %d\n", err); return 1; }
	char **names = calloc(ain->nr_functions, sizeof(char*));
	for (int i = 0; i < ain->nr_functions; i++) {
		const char *n = ain->functions[i].name;
		names[i] = n ? sjis2utf(n, strlen(n)) : strdup("?");
	}
	struct dasm *d = dasm_open(ain);
	for (; !dasm_eof(d); dasm_next(d)) {
		int op = dasm_opcode(d);
		if (op == FUNC) printf("F %d\n", dasm_arg(d, 0));
		else if (op == _MSG) printf("M %d\n", dasm_arg(d, 0));
		else if (op == S_PUSH) printf("S %d\n", dasm_arg(d, 0));
		else if (op == CALLFUNC) {
			int f = dasm_arg(d, 0);
			printf("C %d %s\n", f, (f >= 0 && f < ain->nr_functions) ? names[f] : "?");
		}
	}
	return 0;
}
