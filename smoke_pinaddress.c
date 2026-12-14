#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>

// Raspberry Pi 4 (BCM2711) Physical GPIO Base Address
#define PI4_GPIO_BASE       0xFE200000U
#define BLOCK_SIZE          4096

// Register Offsets in 32-bit words (byte_offset / 4)
#define GPFSEL2_IDX         (0x08 / 4)  // 0xFE200008: Mode select for GPIO 20-29
#define GPSET0_IDX          (0x1C / 4)  // 0xFE20001C: Set output HIGH (GPIO 0-31)
#define GPCLR0_IDX          (0x28 / 4)  // 0xFE200028: Set output LOW  (GPIO 0-31)
#define GPLEV0_IDX          (0x34 / 4)  // 0xFE200034: Read pin levels (GPIO 0-31)
#define GPPUPPDN1_IDX       (0xE8 / 4)  // 0xFE2000E8: Pull-up/down for GPIO 16-31

// Connected BCM Pin Numbers
#define GAS_DO_PIN          26U         // Physical Pin 37 (Input from gas sensor DO)
#define ALERT_LED_PIN       22U         // Physical Pin 15 (Output to alert LED)

// Most MQ modules pull DO LOW (0) when gas exceeds the potentiometer threshold.
// Change to 1U if your specific module outputs HIGH on gas detection.
#define GAS_DETECTED_STATE  0U

static volatile sig_atomic_t keep_running = 1;

static void on_sigint(int sig) {
    (void)sig;
    keep_running = 0;
}

int main(void) {
    signal(SIGINT, on_sigint);

    // 1. Open /dev/mem to access physical hardware addresses (requires sudo)
    int mem_fd = open("/dev/mem", O_RDWR | O_SYNC);
    if (mem_fd < 0) {
        perror("Failed to open /dev/mem (run with sudo)");
        return EXIT_FAILURE;
    }

    // 2. Map 0xFE200000 into a volatile pointer
    volatile uint32_t *gpio = (volatile uint32_t *)mmap(
        NULL,
        BLOCK_SIZE,
        PROT_READ | PROT_WRITE,
        MAP_SHARED,
        mem_fd,
        PI4_GPIO_BASE
    );
    close(mem_fd);

    if (gpio == MAP_FAILED) {
        perror("mmap failed");
        return EXIT_FAILURE;
    }

    // 3. Configure GPIO 26 (0xFE200008, bits 18-20 = 000) as INPUT
    gpio[GPFSEL2_IDX] &= ~(7U << 18);

    // Enable internal pull-up on GPIO 26 (0xFE2000E8, bits 20-21 = 01)
    gpio[GPPUPPDN1_IDX] = (gpio[GPPUPPDN1_IDX] & ~(3U << 20)) | (1U << 20);

    // 4. Configure GPIO 22 (0xFE200008, bits 6-8 = 001) as OUTPUT
    gpio[GPFSEL2_IDX] = (gpio[GPFSEL2_IDX] & ~(7U << 6)) | (1U << 6);

    printf("Reading Gas Sensor at 0xFE200034 (Bit 26)... Press Ctrl+C to stop.\n");

    // 5. Poll GPLEV0 (0xFE200034) bit 26 and control GPIO 22 via GPSET0 / GPCLR0
    while (keep_running) {
        uint32_t sensor_level = (gpio[GPLEV0_IDX] >> GAS_DO_PIN) & 1U;

        if (sensor_level == GAS_DETECTED_STATE) {
            gpio[GPSET0_IDX] = (1U << ALERT_LED_PIN);  // Write bit 22 to 0xFE20001C (HIGH)
            printf("[ALERT] Gas detected! (0xFE200034 bit 26 = %u)\n", sensor_level);
        } else {
            gpio[GPCLR0_IDX] = (1U << ALERT_LED_PIN);  // Write bit 22 to 0xFE200028 (LOW)
            printf("[OK]    Clean air.    (0xFE200034 bit 26 = %u)\n", sensor_level);
        }

        fflush(stdout);
        usleep(500000); // Check every 500 ms
    }

    // 6. Clean shutdown: turn output LOW and release mapped memory
    gpio[GPCLR0_IDX] = (1U << ALERT_LED_PIN);
    munmap((void *)gpio, BLOCK_SIZE);
    printf("\nGPIO 22 cleared and memory unmapped.\n");

    return EXIT_SUCCESS;
}