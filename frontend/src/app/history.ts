import { DatePipe, KeyValuePipe, PercentPipe } from '@angular/common';
import { Component, OnInit, inject, input, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { PredictionPage, PredictionRecord, PredictionService } from './prediction.service';

const when = (s: number) => new Date(s * 1000);

@Component({
  selector: 'app-history', standalone: true, imports: [RouterLink, DatePipe, PercentPipe],
  template: `
  <section>
    <h2>Prediction history</h2>
    @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    @if (data(); as d) {
      @if (d.total === 0) { <p>No predictions yet. <a routerLink="/predict">Make one</a>.</p> }
      @else {
        <table class="table">
          <thead><tr><th>#</th><th>When</th><th>Result</th><th>Confidence</th><th>Model</th><th></th></tr></thead>
          <tbody>
            @for (row of d.items; track row.id) {
              <tr>
                <td>{{ row.id }}</td>
                <td>{{ when(row.created_at) | date:'medium' }}</td>
                <td><span class="badge" [class]="'badge ' + row.prediction">{{ row.prediction }}</span></td>
                <td>{{ confidence(row) | percent:'1.1-1' }}</td>
                <td>{{ row.model_version }}</td>
                <td><a [routerLink]="['/history', row.id]">Details</a></td>
              </tr>
            }
          </tbody>
        </table>
        <div class="pager">
          <button type="button" (click)="load(d.page - 1)" [disabled]="d.page <= 1">Previous</button>
          <span>Page {{ d.page }} of {{ pages(d) }} · {{ d.total }} total</span>
          <button type="button" (click)="load(d.page + 1)" [disabled]="d.page >= pages(d)">Next</button>
        </div>
      }
    }
  </section>`
})
export class HistoryPage implements OnInit {
  private readonly api = inject(PredictionService);
  readonly data = signal<PredictionPage | null>(null);
  readonly error = signal('');
  readonly when = when;
  ngOnInit(): void { this.load(1); }
  load(page: number): void {
    this.api.history(page).subscribe({
      next: d => this.data.set(d),
      error: err => this.error.set(err.error?.error ?? 'Unable to load history.')
    });
  }
  pages(d: PredictionPage): number { return Math.max(1, Math.ceil(d.total / d.per_page)); }
  confidence(r: PredictionRecord): number { return r.probabilities?.[r.prediction] ?? 0; }
}

@Component({
  selector: 'app-history-detail', standalone: true, imports: [RouterLink, DatePipe, KeyValuePipe, PercentPipe],
  template: `
  <section>
    <p><a routerLink="/history">← Back to history</a></p>
    @if (error()) { <p class="error" role="alert">{{ error() }}</p> }
    @if (rec(); as r) {
      <h2>Prediction #{{ r.id }}: <span class="badge" [class]="'badge ' + r.prediction">{{ r.prediction }}</span></h2>
      <p>{{ when(r.created_at) | date:'medium' }} · model {{ r.model_version }}</p>
      @if (r.probabilities) {
        @for (p of r.probabilities | keyvalue; track p.key) { <p>{{ p.key }}: {{ p.value | percent:'1.1-2' }}</p> }
      }
      <h3>Submitted features</h3>
      <table class="table">
        <tbody>@for (f of r.input | keyvalue; track f.key) { <tr><th>{{ f.key }}</th><td>{{ f.value }}</td></tr> }</tbody>
      </table>
    }
  </section>`
})
export class HistoryDetailPage implements OnInit {
  private readonly api = inject(PredictionService);
  readonly id = input.required<string>(); // bound from the :id route parameter
  readonly rec = signal<PredictionRecord | null>(null);
  readonly error = signal('');
  readonly when = when;
  ngOnInit(): void {
    this.api.detail(Number(this.id())).subscribe({
      next: r => this.rec.set(r),
      error: err => this.error.set(err.status === 404 ? 'Prediction not found.' : 'Unable to load prediction.')
    });
  }
}
