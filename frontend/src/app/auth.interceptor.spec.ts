import { TestBed } from '@angular/core/testing';
import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { Router, provideRouter } from '@angular/router';
import { AuthService } from './auth.service';
import { authInterceptor } from './auth.interceptor';

describe('authInterceptor', () => {
  let client: HttpClient;
  let http: HttpTestingController;
  let auth: AuthService;

  beforeEach(() => {
    sessionStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideHttpClient(withInterceptors([authInterceptor])), provideHttpClientTesting(), provideRouter([])]
    });
    client = TestBed.inject(HttpClient);
    http = TestBed.inject(HttpTestingController);
    auth = TestBed.inject(AuthService);
  });

  it('adds the bearer token to API requests only', () => {
    auth.login('a@example.com', 'correct-horse').subscribe();
    http.expectOne('/api/auth/login').flush({ token: 'abc', user: { id: 1, email: 'a@example.com' } });
    client.get('/api/predictions').subscribe();
    expect(http.expectOne('/api/predictions').request.headers.get('Authorization')).toBe('Bearer abc');
    client.get('https://other.example/x').subscribe();
    expect(http.expectOne('https://other.example/x').request.headers.has('Authorization')).toBe(false);
  });

  it('clears the session and redirects to /login on 401', () => {
    auth.login('a@example.com', 'correct-horse').subscribe();
    http.expectOne('/api/auth/login').flush({ token: 'abc', user: { id: 1, email: 'a@example.com' } });
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
    client.get('/api/predictions').subscribe({ error: () => undefined });
    http.expectOne('/api/predictions').flush({ error: 'Authentication required.' }, { status: 401, statusText: 'Unauthorized' });
    expect(auth.loggedIn()).toBe(false);
    expect(navigate).toHaveBeenCalledWith(['/login']);
  });
});
