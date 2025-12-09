/**
 * Generator Utils
 */

export interface DeviceData {
  productId: string;
  deviceName: string;
  deviceId: string;
  firmwareVersion: string;
}

/**
 * Generate a UUIDv7 compatible hex string (32 chars)
 * 48-bit timestamp (ms) + 80-bit random/version/variant
 */
export function generateUuidv7Hex(): string {
  // 1. Get current timestamp in ms (48 bits)
  const timestampMs = Date.now();

  // We need 6 bytes for timestamp
  // JavaScript bitwise operations are 32-bit, so we need to be careful with large numbers.
  // Using BigInt is safer for 48-bit timestamp.
  const tsBig = BigInt(timestampMs);

  const buffer = new Uint8Array(16);

  // Fill first 6 bytes with timestamp (Big Endian)
  // 48 bits = 6 bytes
  buffer[0] = Number((tsBig >> 40n) & 0xffn);
  buffer[1] = Number((tsBig >> 32n) & 0xffn);
  buffer[2] = Number((tsBig >> 24n) & 0xffn);
  buffer[3] = Number((tsBig >> 16n) & 0xffn);
  buffer[4] = Number((tsBig >> 8n) & 0xffn);
  buffer[5] = Number(tsBig & 0xffn);

  // Fill the rest 10 bytes with random values
  for (let i = 6; i < 16; i++) {
    buffer[i] = Math.floor(Math.random() * 256);
  }

  // Set Version to 7 (0111) in the high 4 bits of the 7th byte (index 6)
  buffer[6] = (buffer[6]! & 0x0f) | 0x70;

  // Set Variant to 10xx in the high 2 bits of the 9th byte (index 8)
  buffer[8] = (buffer[8]! & 0x3f) | 0x80;

  // Convert to Hex string (32 chars), no dashes
  return Array.from(buffer)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

/**
 * Generate formatted time string for "ymdh" -> YYYYMMDDHH
 */
function getFormatTime(): string {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  const hour = String(now.getHours()).padStart(2, "0");
  return `${year}${month}${day}${hour}`;
}

/**
 * Generate Device List
 */
export function generateDeviceList(
  productId: string,
  modelName: string,
  firmwareVersion: string,
  count: number
): DeviceData[] {
  const list: DeviceData[] = [];
  const ymdh = getFormatTime();

  for (let i = 0; i < count; i++) {
    const deviceName = `${modelName}-${ymdh}-${i + 1}`;
    const deviceId = `device${generateUuidv7Hex()}`;

    list.push({
      productId,
      deviceName,
      deviceId,
      firmwareVersion,
    });
  }

  return list;
}
