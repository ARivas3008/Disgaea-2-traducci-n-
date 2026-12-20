#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include <unistd.h>
#include <time.h>
#include <fcntl.h>
#include <stdatomic.h>
#include <sys/types.h>
typedef struct {uint32_t type,reserved; uint64_t timestamp; uint32_t windowID,which; int scancode; uint32_t sym; uint16_t mod,raw; bool down,repeat;} Key;
typedef union {uint32_t type;Key key;unsigned char data[128];} Event;
static _Atomic unsigned long frame=0;static unsigned long dense_until=0;static int active=0,held=0;static char dir[2048];
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
static double release_at=0;
static _Atomic unsigned long clear_count=0,draw_count=0, clear_color_count=0;
static int gl_trace=-1;static _Atomic int last_fbo=0;
static void gl_log(const char* kind,unsigned mask,int fbo,unsigned long c,unsigned long d){
 if(gl_trace<0){const char *path=getenv("QA_GL_TRACE");if(!path)return;gl_trace=open(path,O_WRONLY|O_APPEND|O_CREAT,0600);}
 if(gl_trace<0)return;
 char buf[180];int n=snprintf(buf,sizeof(buf),"%lu\t%s\t0x%x\t%d\t%lu\t%lu\n",(unsigned long)frame,kind,mask,fbo,c,d);
 if(n>0&&n<sizeof(buf))write(gl_trace,buf,n);
}
void glClear(unsigned mask){
 void(*real)(unsigned)=dlsym(RTLD_NEXT,"glClear");
 void(*get)(unsigned,int*)=dlsym(RTLD_NEXT,"glGetIntegerv");
 int fbo=-1;if(get)get(0x8CA6,&fbo);
 clear_count++;if(mask&0x4000){clear_color_count++;if(fbo>0)last_fbo=fbo;}
 gl_log("clear",mask,fbo,clear_count,draw_count);
 real(mask);
}
void glDrawArrays(unsigned mode,int first,int n){
 void(*real)(unsigned,int,int)=dlsym(RTLD_NEXT,"glDrawArrays");draw_count++;real(mode,first,n);
}
void glDrawElements(unsigned mode,int n,unsigned type,const void*indices){
 void(*real)(unsigned,int,unsigned,const void*)=dlsym(RTLD_NEXT,"glDrawElements");draw_count++;real(mode,n,type,indices);
}

static void evt(void *win,int code,int down){
 bool (*push)(Event*)=dlsym(RTLD_NEXT,"SDL_PushEvent");
 uint32_t (*get)(int,uint16_t,bool)=dlsym(RTLD_NEXT,"SDL_GetKeyFromScancode");
 uint32_t (*wid)(void*)=dlsym(RTLD_NEXT,"SDL_GetWindowID");
 Event e={0};e.key.type=down?0x300:0x301;e.key.windowID=wid(win);e.key.down=down;e.key.scancode=code;e.key.sym=get(code,0,true);push(&e);
}
static void capture(void*win,const char *tag){
 void*(*gp)(const char*)=dlsym(RTLD_NEXT,"SDL_GL_GetProcAddress");
 if(!gp)return;
 void(*gi)(unsigned,int*)=gp("glGetIntegerv");void(*readp)(int,int,int,int,unsigned,unsigned,void*)=gp("glReadPixels");void(*pk)(unsigned,int)=gp("glPixelStorei");
 if(!gi||!readp||!pk)return;
 int v[4];gi(0x0ba2,v);int w=v[2],h=v[3];if(w==481)w=480;if(w<=0||h<=0||w>3000||h>3000)return;
 unsigned char* b=malloc(w*h*3);if(!b)return;pk(0x0d05,1);readp(0,0,w,h,0x1907,0x1401,b);
 char path[2200],tmp[2205];snprintf(path,sizeof(path),"%s/%s.ppm",dir,tag);snprintf(tmp,sizeof(tmp),"%s.tmp",path);
 FILE*f=fopen(tmp,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",w,h);for(int y=h-1;y>=0;y--)fwrite(b+y*w*3,1,w*3,f);fclose(f);rename(tmp,path);}free(b);
}
static void capture_fbo(void){
 int fbo=last_fbo;if(fbo<=0)return;
 void*(*gp)(const char*)=dlsym(RTLD_NEXT,"SDL_GL_GetProcAddress");if(!gp)return;
 void(*gi)(unsigned,int*)=gp("glGetIntegerv");void(*bind)(unsigned,unsigned)=gp("glBindFramebuffer");
 unsigned(*check)(unsigned)=gp("glCheckFramebufferStatus");void(*readp)(int,int,int,int,unsigned,unsigned,void*)=gp("glReadPixels");
 void(*pk)(unsigned,int)=gp("glPixelStorei");unsigned char(*isfbo)(unsigned)=gp("glIsFramebuffer");
 if(!gi||!bind||!readp||!pk||!check||!isfbo||!isfbo(fbo))return;
 int old=0,align=4;gi(0x8CAA,&old);gi(0x0d05,&align);
 bind(0x8CA8,fbo); // GL_READ_FRAMEBUFFER
 if(check(0x8CA8)==0x8CD5){
  int w=480,h=272;unsigned char *b=malloc(w*h*3);
  if(b){pk(0x0d05,1);readp(0,0,w,h,0x1907,0x1401,b);pk(0x0d05,align);
   char path[2200];snprintf(path,sizeof(path),"%s/fbo_%06lu_%d.ppm",dir,(unsigned long)frame,fbo);
   FILE*f=fopen(path,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",w,h);for(int y=h-1;y>=0;y--)fwrite(b+y*w*3,1,w*3,f);fclose(f);}free(b);
  }
 }
 bind(0x8CA8,old);
}
bool SDL_GL_SwapWindow(void *win){
 bool(*real)(void*)=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow");frame++;
 if(!dir[0]){const char*s=getenv("QA_DIR");if(s)snprintf(dir,sizeof(dir),"%s",s);}
 if(dir[0]){
  char control[2200],shot[2200];snprintf(control,sizeof(control),"%s/key",dir);snprintf(shot,sizeof(shot),"%s/shot",dir);
  if(held && now()>=release_at){evt(win,active,0);held=0;}
  if(!held){FILE*f=fopen(control,"r");if(f){int code=0,ms=100;if(fscanf(f,"%d %d",&code,&ms)>=1 && code>0){evt(win,code,1);active=code;held=1;release_at=now()+ms/1000.0;dense_until=frame+900;}fclose(f);unlink(control);}}
  FILE*f=fopen(shot,"r");if(f){char tag[80]="shot";if(fscanf(f,"%79[A-Za-z0-9_-]",tag)==1)capture(win,tag);fclose(f);unlink(shot);}
  if(frame==10||frame%60==0 || frame<=dense_until){char tag[80];snprintf(tag,sizeof(tag),"frame_%06lu",frame);capture(win,tag);if(frame<=dense_until)capture_fbo();}
 }
 gl_log("swap",0,last_fbo,clear_color_count,draw_count);last_fbo=0;
 return real(win);
}

static int trace_fd=-1;
static int isiso(int fd){
 char p[64],dest[4096];if(fd<0)return 0;
 snprintf(p,sizeof(p),"/proc/self/fd/%d",fd);
 ssize_t n=readlink(p,dest,sizeof(dest)-1);
 if(n<0)return 0;dest[n]=0;
 const char *ref=getenv("QA_ISO");
 return ref&&strcmp(dest,ref)==0;
}
static void tr(const char*kind,long long p,size_t requested,ssize_t actual){
 if(trace_fd<0){const char *path=getenv("QA_TRACE");if(!path)return;
   trace_fd=open(path,O_WRONLY|O_APPEND|O_CREAT,0600);}
 if(trace_fd<0)return;
 char buf[256];int n=snprintf(buf,sizeof(buf),"%lu\t%s\t%lld\t%zu\t%zd\n",(unsigned long)frame,kind,p,requested,actual);
 if(n>0&&n<sizeof(buf))write(trace_fd,buf,n);
}
ssize_t pread64(int fd,void*buf,size_t n,off64_t off){
 ssize_t(*real)(int,void*,size_t,off64_t)=dlsym(RTLD_NEXT,"pread64");
 ssize_t r=real(fd,buf,n,off);
 if(isiso(fd))tr("pread64",off,n,r);
 return r;
}
ssize_t read(int fd,void*buf,size_t n){
 ssize_t(*real)(int,void*,size_t)=dlsym(RTLD_NEXT,"read");
 int match=isiso(fd);off_t off=match?lseek(fd,0,SEEK_CUR):0;
 ssize_t r=real(fd,buf,n);if(match)tr("read",off,n,r);return r;
}
size_t fread(void*buf,size_t size,size_t n,FILE*f){
 size_t(*real)(void*,size_t,size_t,FILE*)=dlsym(RTLD_NEXT,"fread");
 int match=isiso(fileno(f));off64_t p=match?ftello64(f):0;
 size_t r=real(buf,size,n,f);if(match)tr("fread",p,n*size,r*size);return r;
}

