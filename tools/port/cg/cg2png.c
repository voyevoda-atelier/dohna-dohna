// SPDX-License-Identifier: GPL-2.0-or-later
// cg2png <CG file> <output.png>: decodes an AliceSoft image (qnt, pcf, ajp, dcf...) to PNG
#include <stdio.h>
#include "system4/cg.h"
int main(int argc, char **argv) {
	struct cg *cg = cg_load_file(argv[1]);
	if (!cg) { fprintf(stderr, "failed: %s\n", argv[1]); return 1; }
	FILE *f = fopen(argv[2], "wb");
	int r = cg_write(cg, ALCG_PNG, f);
	fclose(f);
	printf("%s : %dx%d\n", argv[2], cg->metrics.w, cg->metrics.h);
	return !r;
}
