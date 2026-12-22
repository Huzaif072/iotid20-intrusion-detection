import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from './auth.service';

function message(err: { status?: number; error?: { error?: string } }): string {
  return err.error?.error ?? (err.status ? `Request failed (${err.status}).` : 'Cannot reach the server.');
}

@Component({
  selector: 'app-login', standalone: true, imports: [FormsModule, RouterLink],
  template: `
  <section class="auth-card">
    <h2>Log in</h2>
    <form (ngSubmit)="submit()">
      <label>Email <input type="email" name="email" [(ngModel)]="email" required autocomplete="username" /></label>
      <label>Password <input type="password" name="password" [(ngModel)]="password" required autocomplete="current-password" /></label>
      @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
      <button type="submit" [disabled]="busy()">{{ busy() ? 'Signing in…' : 'Log in' }}</button>
    </form>
    <p>No account? <a routerLink="/register">Register</a></p>
  </section>`
})
export class LoginPage {
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  email = ''; password = '';
  readonly busy = signal(false);
  readonly error = signal('');
  submit(): void {
    this.busy.set(true); this.error.set('');
    this.auth.login(this.email, this.password).subscribe({
      next: () => void this.router.navigate(['/predict']),
      error: err => { this.error.set(message(err)); this.busy.set(false); }
    });
  }
}

@Component({
  selector: 'app-register', standalone: true, imports: [FormsModule, RouterLink],
  template: `
  <section class="auth-card">
    <h2>Create an account</h2>
    <form (ngSubmit)="submit()">
      <label>Email <input type="email" name="email" [(ngModel)]="email" required autocomplete="username" /></label>
      <label>Password (8–72 characters) <input type="password" name="password" [(ngModel)]="password" required minlength="8" maxlength="72" autocomplete="new-password" /></label>
      @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
      <button type="submit" [disabled]="busy()">{{ busy() ? 'Creating…' : 'Register' }}</button>
    </form>
    <p>Already registered? <a routerLink="/login">Log in</a></p>
  </section>`
})
export class RegisterPage {
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  email = ''; password = '';
  readonly busy = signal(false);
  readonly error = signal('');
  submit(): void {
    this.busy.set(true); this.error.set('');
    this.auth.register(this.email, this.password).subscribe({
      next: () => this.auth.login(this.email, this.password).subscribe({
        next: () => void this.router.navigate(['/predict']),
        error: err => { this.error.set(message(err)); this.busy.set(false); }
      }),
      error: err => { this.error.set(message(err)); this.busy.set(false); }
    });
  }
}
