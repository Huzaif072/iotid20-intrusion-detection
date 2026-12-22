import { Injectable, computed, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { tap } from 'rxjs';

export interface User { id: number; email: string; }
interface LoginResponse { token: string; user: User; }

const KEY = 'iotid20.session';

/** Keeps the bearer token in sessionStorage (cleared when the tab closes). */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);
  private readonly session = signal<LoginResponse | null>(AuthService.restore());
  readonly user = computed(() => this.session()?.user ?? null);
  readonly loggedIn = computed(() => this.session() !== null);

  private static restore(): LoginResponse | null {
    try {
      const raw = sessionStorage.getItem(KEY);
      return raw ? (JSON.parse(raw) as LoginResponse) : null;
    } catch { return null; }
  }

  token(): string | null { return this.session()?.token ?? null; }

  register(email: string, password: string) {
    return this.http.post<User>('/api/auth/register', { email, password });
  }

  login(email: string, password: string) {
    return this.http.post<LoginResponse>('/api/auth/login', { email, password }).pipe(
      tap(res => { sessionStorage.setItem(KEY, JSON.stringify(res)); this.session.set(res); })
    );
  }

  /** Revokes the token on the server (best effort) and clears local state. */
  logout(): void {
    if (this.session()) this.http.post('/api/auth/logout', {}).subscribe({ error: () => undefined });
    this.clear();
    void this.router.navigate(['/login']);
  }

  /** Local-only reset, used when the server says the token is no longer valid. */
  clear(): void {
    sessionStorage.removeItem(KEY);
    this.session.set(null);
  }
}
