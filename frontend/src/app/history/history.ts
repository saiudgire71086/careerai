import { Component, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { rxResource } from '@angular/core/rxjs-interop';
import { SlicePipe, JsonPipe } from '@angular/common';
import { map } from 'rxjs';

interface AnalysisResult {
  skills?: string[];
  missing_skills?: string[];
  roadmap?: string[];
  interview_questions?: string[];
}

interface Report {
  id: number;
  resume: string;
  result: AnalysisResult;
}

import { environment } from '../../environments/environment';

@Component({
  selector: 'app-history',
  imports: [SlicePipe, JsonPipe],
  templateUrl: './history.html',
  styleUrl: './history.scss'
})
export class History {
  private http = inject(HttpClient);

  // Using the brand new Angular v19 rxResource API!
  historyResource = rxResource({
    stream: () => this.http.get<{history: Report[]}>(`${environment.apiUrl}/api/history`, { withCredentials: true }).pipe(map(res => res.history)),
    defaultValue: [] as Report[]
  });
}
