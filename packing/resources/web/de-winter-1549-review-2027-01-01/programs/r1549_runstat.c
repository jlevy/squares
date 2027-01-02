/* Run a command and report its exit status, wall time, CPU time and peak resident memory on stderr.
 * Usage: r1549_runstat command [arguments...]
 * It decides nothing; the receipts of this packet quote its last line. */
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

int main(int argc, char** argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: r1549_runstat command [arguments...]\n");
        return 2;
    }
    struct timespec begin, end;
    clock_gettime(CLOCK_MONOTONIC, &begin);
    const pid_t child = fork();
    if (child < 0) return 2;
    if (child == 0) {
        execvp(argv[1], argv + 1);
        _exit(127);
    }
    int status = 0;
    struct rusage use;
    if (wait4(child, &status, 0, &use) < 0) return 2;
    clock_gettime(CLOCK_MONOTONIC, &end);
    const double wall = (double)(end.tv_sec - begin.tv_sec) + (double)(end.tv_nsec - begin.tv_nsec) / 1e9;
    const double user = (double)use.ru_utime.tv_sec + (double)use.ru_utime.tv_usec / 1e6;
    const double sys = (double)use.ru_stime.tv_sec + (double)use.ru_stime.tv_usec / 1e6;
    const int code = WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
    fprintf(stderr, "runstat: exit %d, wall %.1f s, user %.1f s, system %.1f s, peak resident %ld KiB\n", code, wall, user, sys, use.ru_maxrss);
    return code;
}
