import { isStaticDemo } from './runtime';

describe('isStaticDemo', () => {
  it('is true only for GitHub Pages hosts', () => {
    expect(isStaticDemo('huzaif072.github.io')).toBe(true);
    expect(isStaticDemo('localhost')).toBe(false);
    expect(isStaticDemo('ec2-1-2-3-4.compute.amazonaws.com')).toBe(false);
    expect(isStaticDemo('203.0.113.10')).toBe(false);
  });
});
