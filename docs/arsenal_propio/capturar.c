/* Lector opcional del framebuffer de SDL2 para las pruebas. No modifica el juego. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

void SDL_GL_SwapWindow(void *window)
{
    static void (*next)(void *);
    static void (*drawable)(void *, int *, int *);
    static void (*read_pixels)(int, int, int, int, unsigned, unsigned, void *);
    static void (*packing)(unsigned, int);
    static unsigned frame;
    static unsigned first;
    const char *dir = getenv("ARSENAL_FRAMES");
    if (!next) {
        next = dlsym(RTLD_NEXT, "SDL_GL_SwapWindow");
        drawable = dlsym(RTLD_NEXT, "SDL_GL_GetDrawableSize");
        void *(*proc)(const char *) = dlsym(RTLD_NEXT, "SDL_GL_GetProcAddress");
        read_pixels = proc("glReadPixels");
        packing = proc("glPixelStorei");
    }
    ++frame;
    if (dir && !first && frame % 6 == 0) {
        char marker[4096];
        snprintf(marker, sizeof marker, "%s/despegue", dir);
        if (access(marker, F_OK) == 0)
            first = frame;
    }
    if (first && read_pixels && packing && frame % 6 == 0 && frame-first <= 750) {
        int width, height;
        drawable(window, &width, &height);
        size_t row = 3u * width;
        unsigned char *rgb = malloc(row * height);
        if (rgb) {
            char path[4096];
            packing(0x0D05, 1); /* GL_PACK_ALIGNMENT */
            read_pixels(0, 0, width, height, 0x1907, 0x1401, rgb); /* RGB, unsigned byte */
            packing(0x0D05, 4);
            snprintf(path, sizeof path, "%s/%04u.ppm", dir, frame);
            FILE *output = fopen(path, "wb");
            if (output) {
                fprintf(output, "P6\n%d %d\n255\n", width, height);
                for (int y = height; y-- > 0;)
                    fwrite(rgb + y * row, 1, row, output);
                fclose(output);
            }
            free(rgb);
        }
    }
    next(window);
}
