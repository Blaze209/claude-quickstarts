import { isValidBase64 } from './route';

describe('isValidBase64', () => {
  it('should return true for valid base64', () => {
    const valid = Buffer.from('hello').toString('base64');
    expect(isValidBase64(valid)).toBe(true);
  });

  it('should return false for invalid base64', () => {
    expect(isValidBase64('invalid!')).toBe(false);
  });
});
