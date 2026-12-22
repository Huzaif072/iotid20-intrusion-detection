import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { AuthService } from './auth.service';

describe('AuthService', () => {
  let auth: AuthService;
  let http: HttpTestingController;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])] });
    auth = TestBed.inject(AuthService);
    http = TestBed.inject(HttpTestingController);
  });

  it('starts logged out', () => {
    expect(auth.loggedIn()).toBe(false);
    expect(auth.token()).toBeNull();
  });

  it('stores the session after login and clears it on clear()', () => {
    auth.login('a@example.com', 'correct-horse').subscribe();
    const req = http.expectOne('/api/auth/login');
    expect(req.request.body).toEqual({ email: 'a@example.com', password: 'correct-horse' });
    req.flush({ token: 't'.repeat(64), user: { id: 1, email: 'a@example.com' } });
    expect(auth.loggedIn()).toBe(true);
    expect(auth.user()?.email).toBe('a@example.com');
    expect(sessionStorage.getItem('iotid20.session')).toContain('a@example.com');
    auth.clear();
    expect(auth.loggedIn()).toBe(false);
    expect(sessionStorage.getItem('iotid20.session')).toBeNull();
  });
});
