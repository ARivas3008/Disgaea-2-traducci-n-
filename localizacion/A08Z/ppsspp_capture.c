#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <unistd.h>
typedef void SDL_Window;
static unsigned seq=0;static time_t last=0;
void SDL_GL_SwapWindow(SDL_Window *w) {
    static void (*real)(SDL_Window*)=NULL;
    if(!real) real=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow");
    time_t now=time(NULL);
    if(now!=last) {
        last=now; void (*size)(SDL_Window*,int*,int*)=dlsym(RTLD_NEXT,"SDL_GL_GetDrawableSize");
        void *(*getproc)(const char*)=dlsym(RTLD_NEXT,"SDL_GL_GetProcAddress");
        if(size&&getproc){
          int x,y;size(w,&x,&y);
          void (*readpix)(int,int,int,int,unsigned,unsigned,void*)=getproc("glReadPixels");
          if(readpix&&x>0&&y>0&&x<4096&&y<4096){
             uint8_t *b=malloc((size_t)x*y*4);readpix(0,0,x,y,0x1908,0x1401,b);
             const char*dir=getenv("CAPTURE_DIR");if(dir) {
               char path[4096];snprintf(path,sizeof(path),"%s/%04u.ppm",dir,seq++);
               FILE *f=fopen(path,"wb");if(f){fprintf(f,"P6\n%d %d\n255\n",x,y);uint8_t* row=malloc(x*3);for(int r=y-1;r>=0;r--){for(int c=0;c<x;c++){size_t j=((size_t)r*x+c)*4;row[c*3]=b[j];row[c*3+1]=b[j+1];row[c*3+2]=b[j+2];}fwrite(row,1,x*3,f);}free(row);fclose(f);}
             }free(b);
          }
        }
    }real(w);
}
