#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
#include <time.h>
typedef struct {uint32_t type,timestamp,windowID; uint8_t state,repeat,pad2,pad3; int scancode,sym;uint16_t mod;uint32_t unused;} Key;
typedef union {uint32_t type;Key key;unsigned char data[56];} Event;
static unsigned long frame=0,last=0;static int active=0,held=0;static char dir[2048];
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
static double release_at=0;
static void evt(void *win,int code,int down){
 int (*push)(Event*)=dlsym(RTLD_NEXT,"SDL_PushEvent");
 int (*get)(int)=dlsym(RTLD_NEXT,"SDL_GetKeyFromScancode");
 uint32_t (*wid)(void*)=dlsym(RTLD_NEXT,"SDL_GetWindowID");
 Event e={0};e.key.type=down?0x300:0x301;e.key.windowID=wid(win);e.key.state=down;e.key.scancode=code;e.key.sym=get(code);push(&e);
}
static void capture(void*win,const char *tag){
 void*(*gp)(const char*)=dlsym(RTLD_NEXT,"SDL_GL_GetProcAddress");
 if(!gp)return;
 void(*gi)(unsigned,int*)=gp("glGetIntegerv");void(*readp)(int,int,int,int,unsigned,unsigned,void*)=gp("glReadPixels");void(*pk)(unsigned,int)=gp("glPixelStorei");
 if(!gi||!readp||!pk)return;
 int v[4];gi(0x0ba2,v);int w=v[2],h=v[3];if(w<=0||h<=0||w>3000||h>3000)return;
 unsigned char* b=malloc(w*h*3);if(!b)return;pk(0x0d05,1);readp(0,0,w,h,0x1907,0x1401,b);
 char path[2200],tmp[2205];snprintf(path,sizeof(path),"%s/%s.ppm",dir,tag);snprintf(tmp,sizeof(tmp),"%s.tmp",path);
 FILE*f=fopen(tmp,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",w,h);for(int y=h-1;y>=0;y--)fwrite(b+y*w*3,1,w*3,f);fclose(f);rename(tmp,path);}free(b);
}
void SDL_GL_SwapWindow(void *win){
 void(*real)(void*)=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow");frame++;
 if(!dir[0]){const char*s=getenv("QA_DIR");if(s)snprintf(dir,sizeof(dir),"%s",s);}
 if(dir[0]){
  char control[2200],shot[2200];snprintf(control,sizeof(control),"%s/key",dir);snprintf(shot,sizeof(shot),"%s/shot",dir);
  if(held && now()>=release_at){evt(win,active,0);held=0;}
  if(!held){FILE*f=fopen(control,"r");if(f){int code=0,ms=100;if(fscanf(f,"%d %d",&code,&ms)>=1 && code>0){evt(win,code,1);active=code;held=1;release_at=now()+ms/1000.0;}fclose(f);unlink(control);}}
  FILE*f=fopen(shot,"r");if(f){char tag[80]="shot";if(fscanf(f,"%79[A-Za-z0-9_-]",tag)==1)capture(win,tag);fclose(f);unlink(shot);}
  if(frame==10||frame%300==0){char tag[80];snprintf(tag,sizeof(tag),"frame_%06lu",frame);capture(win,tag);}
 }
 real(win);
}


