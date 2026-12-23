#include <libchdr/chd.h>
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){chd_file*f;chd_error e=chd_open(v[1],CHD_OPEN_READ,NULL,&f);if(e){printf("open: %s\n",chd_error_string(e));return 1;}
const chd_header*h=chd_get_header(f);printf("logical %llu hunk %u n %u\n",(unsigned long long)h->logicalbytes,h->hunkbytes,h->totalhunks);fflush(stdout);
FILE*o=fopen(v[2],"wb");char*b=malloc(h->hunkbytes);setvbuf(o,NULL,_IOFBF,1<<22);unsigned bad=0;
for(unsigned i=0;i<h->totalhunks;i++){e=chd_read(f,i,b);if(e){if(bad++<5)printf("hunk %u: %s\n",i,chd_error_string(e));}
if(fwrite(b,1,h->hunkbytes,o)!=h->hunkbytes){perror("write");return 2;}}
fclose(o);printf("done bad=%u\n",bad);return 0;}
