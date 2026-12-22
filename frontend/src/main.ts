import { bootstrapApplication } from '@angular/platform-browser';
import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { provideRouter } from '@angular/router';
import { App } from './app/app';
import { authInterceptor } from './app/auth.interceptor';
import { routes } from './app/app.routes';
import { isStaticDemo } from './app/runtime';

// The static Pages demo has no API, so it gets no router and no interceptor.
bootstrapApplication(App, {
  providers: isStaticDemo()
    ? [provideHttpClient()]
    : [provideHttpClient(withInterceptors([authInterceptor])), provideRouter(routes)]
}).catch(console.error);
