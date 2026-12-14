// SPDX-License-Identifier: GPL-2.0-or-later
// afa_extract <archive.afa> <folder> [pattern...]: lists the entries (always, in <folder>/_list.tsv)
// and extracts those whose name contains one of the patterns.
// Reads the data directly from the index table (afa_load_file crashed on some v3 archives).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include "system4/afa.h"
#include "system4/archive.h"
#include "system4/string.h"
#include "system4/utfsjis.h"
int main(int argc, char **argv) {
	if (argc < 3) return 2;
	int err = 0;
	struct afa_archive *ar = afa_open(argv[1], 0, &err);
	if (!ar) { fprintf(stderr, "cannot open: %s\n", archive_strerror(err)); return 1; }
	mkdir(argv[2], 0755);
	char lp[1024]; snprintf(lp, sizeof lp, "%s/_list.tsv", argv[2]);
	FILE *list = fopen(lp, "w"), *in = fopen(argv[1], "rb");
	int n = 0;
	for (uint32_t i = 0; i < ar->nr_files; i++) {
		struct afa_entry *e = &ar->files[i];
		const char *name = e->name->text;
		fprintf(list, "%u\t%u\t%s\n", i, e->size, name);
		for (int k = 3; k < argc; k++) {
			if (!strstr(name, argv[k])) continue;
			uint8_t *buf = malloc(e->size);
			fseeko(in, (off_t)ar->data_start + e->off, SEEK_SET);
			if (fread(buf, e->size, 1, in) != 1) { fprintf(stderr, "cannot read entry %u\n", i); free(buf); break; }
			char *u = sjis2utf(name, 0); char path[1024]; snprintf(path, sizeof path, "%s/%s", argv[2], u); free(u);
			for (char *p = path + strlen(argv[2]) + 1; *p; p++) if (*p == '\\' || *p == '/') *p = '_';
			FILE *f = fopen(path, "wb"); if (!f) { perror(path); free(buf); break; } fwrite(buf, 1, e->size, f); fclose(f); free(buf); n++;
			break;
		}
	}
	fclose(list); fclose(in);
	printf("%u entries, %d extracted\n", ar->nr_files, n);
	return 0;
}
