#include <math.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    for (int step = 0;; step++) {
        float aqi = 60.0f + 50.0f * sinf(step * 0.3f);
        printf("CABIN_AQI=%.1f\n", aqi);
        fflush(stdout);
        sleep(5);
    }
    return 0;
}
