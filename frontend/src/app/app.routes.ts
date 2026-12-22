import { Routes } from '@angular/router';
import { authGuard } from './auth.guard';
import { LoginPage, RegisterPage } from './auth-pages';
import { HistoryDetailPage, HistoryPage } from './history';
import { PredictPage } from './predict';

export const routes: Routes = [
  { path: 'login', component: LoginPage },
  { path: 'register', component: RegisterPage },
  { path: 'predict', component: PredictPage, canActivate: [authGuard] },
  { path: 'history', component: HistoryPage, canActivate: [authGuard] },
  { path: 'history/:id', component: HistoryDetailPage, canActivate: [authGuard] },
  { path: '', pathMatch: 'full', redirectTo: 'predict' },
  { path: '**', redirectTo: 'predict' }
];
