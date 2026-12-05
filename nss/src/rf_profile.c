// SPDX-License-Identifier: GPL-2.0-only
/* Patch generated RAM copies, never ART or flash. Board SHA is gated by caller. */
#define _POSIX_C_SOURCE 200809L
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#define SIZE 0x20000
#define FIRST 0x47be
#define LAST 0x4cb2
static uint16_t checksum(const unsigned char *b) {
 uint16_t sum=0; for(size_t i=0;i<SIZE;i+=2)sum^=b[i]|((uint16_t)b[i+1]<<8); return sum;
}
static int load(const char *p,unsigned char *b) {
 struct stat st; int fd=open(p,O_RDONLY); if(fd<0)return -1;
 int ok=!fstat(fd,&st)&&S_ISREG(st.st_mode)&&st.st_size==SIZE;
 size_t n=0; while(ok&&n<SIZE){ssize_t r=read(fd,b+n,SIZE-n);if(r<=0){ok=0;break;}n+=(size_t)r;}
 close(fd); return ok&&checksum(b)==0xffff?0:-1;
}
static int save(const char *p,const unsigned char *b) {
 int fd=open(p,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return -1;
 size_t n=0;while(n<SIZE){ssize_t r=write(fd,b+n,SIZE-n);if(r<=0){close(fd);unlink(p);return -1;}n+=(size_t)r;}
 return close(fd);
}
int main(int argc,char **argv) {
 unsigned char board[SIZE],cal[SIZE];
 if(argc!=5){fprintf(stderr,"Use: rf-profile BOARD CAL OUTPUT_BOARD OUTPUT_CAL\n");return 2;}
 if(load(argv[1],board)||load(argv[2],cal)||memcmp(board+FIRST,cal+FIRST,LAST-FIRST)){
  fprintf(stderr,"Unsupported BDF/calibration size, checksum or target table\n");return 3;
 }
 unsigned count=0;for(size_t i=FIRST;i<LAST;i++)if(board[i]>=1&&board[i]<=0x3e)count++;
 if(count!=1080){fprintf(stderr,"Unexpected target count\n");return 4;}
 unsigned char *buffers[]={board,cal};
 for(unsigned n=0;n<2;n++){
  unsigned char *b=buffers[n];
  for(size_t i=FIRST;i<LAST;i++)if(b[i]>=1&&b[i]<=0x3e)b[i]+=32;
  b[10]=b[11]=0;uint16_t sum=checksum(b)^0xffff;b[10]=sum&255;b[11]=sum>>8;
  if(checksum(b)!=0xffff)return 5;
 }
 if(save(argv[3],board)||save(argv[4],cal)){perror("RF profile output");return 6;}
 return 0;
}
