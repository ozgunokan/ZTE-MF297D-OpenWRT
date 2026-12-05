// SPDX-License-Identifier: GPL-2.0-only
/* Experimental target profiles; regulatory/CTL limits remain unchanged.
 * Profile names describe requested targets, not measured RF output. */
#define _POSIX_C_SOURCE 200809L
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#define SIZE 131072
#define FIRST 0x45c8
#define LAST 0x4686
static uint16_t checksum(const unsigned char *b) {
 uint16_t v=0;for(size_t i=0;i<SIZE;i+=2)v^=b[i]|((uint16_t)b[i+1]<<8);return v;
}
static int load(const char *name,unsigned char *b,size_t *len,int tail) {
 struct stat st;int f=open(name,O_RDONLY);if(f<0)return -1;
 int ok=!fstat(f,&st)&&S_ISREG(st.st_mode)&&(st.st_size==SIZE||(tail&&st.st_size==SIZE+1));
 size_t n=0;*len=ok?(size_t)st.st_size:0;
 while(ok&&n<*len){ssize_t r=read(f,b+n,*len-n);if(r<=0){ok=0;break;}n+=(size_t)r;}
 close(f);return ok&&checksum(b)==0xffff&&(*len==SIZE||b[SIZE]==0)?0:-1;
}
static int save(const char *name,const unsigned char *b,size_t len) {
 int f=open(name,O_WRONLY|O_CREAT|O_EXCL,0600);if(f<0)return -1;
 size_t n=0;while(n<len){ssize_t r=write(f,b+n,len-n);if(r<=0){close(f);unlink(name);return -1;}n+=(size_t)r;}
 return close(f);
}
int main(int argc,char **argv) {
 unsigned char board[SIZE+1],cal[SIZE+1];size_t boardlen,callen;
 unsigned boost=20,cck=0;
 if(argc!=5&&argc!=6){fprintf(stderr,"Use: rf2g-profile BOARD CAL OUTPUT_BOARD OUTPUT_CAL [24|26|30]\n");return 2;}
 if(argc==6){
  if(!strcmp(argv[5],"24")){}
  else if(!strcmp(argv[5],"26")){boost=28;cck=0x5c;}
  else if(!strcmp(argv[5],"30")){boost=44;cck=0x6c;}
  else{fprintf(stderr,"Unsupported target profile\n");return 2;}
 }
 if(load(argv[1],board,&boardlen,1)||load(argv[2],cal,&callen,0)||
    memcmp(board+0x45be,cal+0x45be,LAST-0x45be)){
  fprintf(stderr,"Unsupported 2 GHz BDF/calibration\n");return 3;
 }
 for(size_t i=0x45be;i<0x45c5;i++)if(board[i]!=0x54)return 4;
 for(size_t i=FIRST;i<LAST;i++)if(board[i]<0x2c||board[i]>0x40)return 4;
 unsigned char *buffers[]={board,cal};
 for(unsigned n=0;n<2;n++){
  unsigned char *b=buffers[n];
  if(cck)for(size_t i=0x45be;i<0x45c5;i++)b[i]=(unsigned char)cck;
  for(size_t i=FIRST;i<LAST;i++)b[i]+=(unsigned char)boost;
  b[10]=b[11]=0;uint16_t v=checksum(b)^0xffff;b[10]=v&255;b[11]=v>>8;
  if(checksum(b)!=0xffff)return 5;
 }
 if(save(argv[3],board,boardlen)||save(argv[4],cal,callen)){perror("2 GHz profile output");return 6;}
 return 0;
}
