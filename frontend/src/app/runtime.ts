/**
 * The GitHub Pages build is a static demonstration with no API behind it.
 * Only the *.github.io host counts as static: localhost, Docker and EC2 all run the full app.
 */
export const isStaticDemo = (host: string = window.location.hostname): boolean => host.endsWith('.github.io');
