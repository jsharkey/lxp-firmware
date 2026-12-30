/*
 * Clock / system init, modelled on the original images' SystemInit: HSION on,
 * RCC->CFGR cleared, HSE/PLL off, then HSE and PLL up again, then SCB->VTOR.
 *
 * The crystal is 16 MHz on every model, but the chips and speeds differ: 120 MHz on
 * the 12000XP, 72 on the 18kPV, 48 on the 6000XP. The register values come from the
 * active variant (inv_clock_t); docs/01, "Chip and clock per model", has the evidence.
 * Every serial port, the CAN bus and the 1 ms tick depend on them.
 */
#include "stm32f103.h"
#include "inv/variant.h"

uint32_t SystemCoreClock;           /* set in SystemInit, which runs after .data/.bss are up */

void SystemInit(void)
{
    const inv_clock_t *c = &inv_variant()->clock;

    /* 1. Back to HSI: a bootloader may have left the PLL running */
    RCC->CR |= RCC_CR_HSION;
    RCC->CFGR = 0;
    while (RCC->CFGR & RCC_CFGR_SWS) { }
    RCC->CR &= ~(RCC_CR_HSEON | RCC_CR_PLLON | (c->cfgr2 ? RCC_CR_PLL2ON : 0U));

    /* 2. Flash: prefetch and wait states */
    FLASH->ACR = FLASH_ACR_PRFTBE | c->flash_latency;

    /* 3. Start HSE */
    RCC->CR |= RCC_CR_HSEON;
    while (!(RCC->CR & RCC_CR_HSERDY)) { }

    /* 4. PLL2 feeds the PLL on chips that have it */
    if (c->cfgr2) {
        RCC->CFGR2 = c->cfgr2;
        RCC->CR |= RCC_CR_PLL2ON;
        while (!(RCC->CR & RCC_CR_PLL2RDY)) { }
    }

    /* 5. Bus prescalers AHB/1, APB1/2, APB2/1, and the PLL */
    RCC->CFGR = RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV2 | RCC_CFGR_PPRE2_DIV1 | c->cfgr_pll;
    RCC->CR   |= RCC_CR_PLLON;
    while (!(RCC->CR & RCC_CR_PLLRDY)) { }

    /* 6. Switch SYSCLK to PLL */
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) { }
    SystemCoreClock = c->sysclk_hz;

    /* 7. Vector table base. On a monolithic image (12000XP) this is the flash
     * base; on an App-over-bootloader image (18kPV) the App's vectors are
     * relocated (0x0800C800), so take it from the active variant descriptor
     * rather than hard-coding FLASH_BASE_ADDR. */
    SCB->VTOR = inv_variant()->vector_addr;
}
