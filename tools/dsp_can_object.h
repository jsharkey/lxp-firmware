/* One CAN message object: the arbitration, mask and control words as the interface registers hold them, and the data. */
typedef struct { uint32_t arb, mask, ctl; uint8_t data[8]; } object_t;
enum { VALID = 1u << 31, TRANSMIT = 1 << 29, ID = 0x1FFFFFFF,                             /* arbitration */
       NEW = 1 << 15, LOST = 1 << 14, PENDING = 1 << 13, USE_MASK = 1 << 12, TX_INT = 1 << 11, RX_INT = 1 << 10, REQUEST = 1 << 8 };
