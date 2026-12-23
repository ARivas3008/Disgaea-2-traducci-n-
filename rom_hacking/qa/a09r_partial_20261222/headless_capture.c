#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/stat.h>
/* Generic local SDL capture/input adapter, no game code. */
typedef struct {uint32_t type,timestamp,windowID;uint8_t state,repeat,padding2,padding3;int scancode,sym;uint16_t mod;uint32_t unused;} Key;
typedef union {uint32_t type; Key key; uint8_t pad[56];} Event;
static void *sym(const char*n){return dlsym(RTLD_NEXT,n);}
static long ms(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000+t.tv_nsec/1000000;}
static long last=0,cmd_last=0,release_time=0;static int code=0,key=0;static unsigned count=0;
void SDL_GL_SwapWindow(void*w){
 void(*real)(void*)=sym("SDL_GL_SwapWindow");long now=ms();
 if(now-last>1400){last=now;int width=0,height=0;void(*sz)(void*,int*,int*)=sym("SDL_GL_GetDrawableSize");void*(*gp)(const char*)=sym("SDL_GL_GetProcAddress");
  if(sz&&gp){sz(w,&width,&height);void(*rp)(int,int,int,int,unsigned,unsigned,void*)=gp("glReadPixels");
   const char*dir=getenv("CAPTURE_DIR");if(dir&&rp&&width>0&&height>0&&width<2500&&height<2500){unsigned char*p=malloc((size_t)width*height*4);if(p){rp(0,0,width,height,0x1908,0x1401,p);char name[2048];snprintf(name,sizeof(name),"%s/frame_%04u.ppm",dir,count++);FILE*f=fopen(name,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",width,height);for(int y=height-1;y>=0;y--)for(int x=0;x<width;x++)fwrite(p+4*(y*width+x),1,3,f);fclose(f);}free(p);}}
  }
 }
 real(w);
}
static int fake(Event*e,int down){memset(e,0,sizeof(*e));e->key.type=down?0x300:0x301;e->key.state=down?1:0;e->key.scancode=code;e->key.sym=key;return 1;}
int SDL_PollEvent(Event*e){int(*real)(Event*)=sym("SDL_PollEvent");if(!e)return real(e);long now=ms();
 if(release_time&&now>=release_time){release_time=0;return fake(e,0);}
 if(!release_time&&now-cmd_last>100){cmd_last=now;const char*fn=getenv("CAPTURE_COMMAND");if(fn){FILE*f=fopen(fn,"r");if(f){int duration=0;int n=fscanf(f,"%d %d %d",&code,&key,&duration);fclose(f);unlink(fn);if(n==3){release_time=now+duration;return fake(e,1);}}}}
 return real(e);
}
