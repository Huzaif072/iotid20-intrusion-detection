import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { AuthService } from './auth.service';
import { isStaticDemo } from './runtime';

@Component({
  selector: 'app-root', standalone: true,
  imports: [RouterOutlet, RouterLink, RouterLinkActive],
  template: `
  <main class="shell">
    <header>
      <p class="eyebrow">DEVOPS LAB · RESEARCH PROTOTYPE</p>
      <h1>IoTID20 Intrusion Detection</h1>
      <p>Binary network flow classification · 83 original features · PHP API + Flask inference</p>
    </header>
    @if (staticDemo) {
      <div class="notice">Static GitHub Pages demonstration. Accounts, history and predictions need the PHP API and ML service, which run locally, with Docker Compose, or on a server.</div>
    } @else {
      <div class="topbar">
        <nav>
          @if (auth.loggedIn()) {
            <a routerLink="/predict" routerLinkActive="active">Predict</a>
            <a routerLink="/history" routerLinkActive="active">History</a>
          } @else {
            <a routerLink="/login" routerLinkActive="active">Log in</a>
            <a routerLink="/register" routerLinkActive="active">Register</a>
          }
        </nav>
        @if (auth.user(); as u) {
          <span class="who">{{ u.email }} · <button type="button" class="linklike" (click)="auth.logout()">Log out</button></span>
        }
      </div>
      <router-outlet />
    }
    <footer>Research/teaching prototype — not a production intrusion-prevention system.</footer>
  </main>`
})
export class App {
  readonly auth = inject(AuthService);
  readonly staticDemo = isStaticDemo();
}
