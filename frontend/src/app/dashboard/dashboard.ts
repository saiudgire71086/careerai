import { Component, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

interface AnalysisResult {
  skills?: string[];
  missing_skills?: string[];
  roadmap?: string[];
  interview_questions?: string[];
  error?: string;
}

import { environment } from '../../environments/environment';

@Component({
  selector: 'app-dashboard',
  imports: [FormsModule],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.css'
})
export class Dashboard {
  private http = inject(HttpClient);

  role = signal('');
  resumeText = signal('');
  selectedFile = signal<File | null>(null);
  
  isAnalyzing = signal(false);
  errorMessage = signal('');
  result = signal<AnalysisResult | null>(null);

  onFileSelected(event: any) {
    const file = event.target.files[0];
    if (file) {
      this.selectedFile.set(file);
    }
  }

  onSubmit(event: Event) {
    event.preventDefault();
    this.isAnalyzing.set(true);
    this.errorMessage.set('');
    this.result.set(null);

    const formData = new FormData();
    formData.append('role', this.role());
    if (this.resumeText()) {
      formData.append('resume_text', this.resumeText());
    }
    if (this.selectedFile()) {
      formData.append('resume', this.selectedFile() as File);
    }

    this.http.post<AnalysisResult>(`${environment.apiUrl}/api/analyze`, formData, { withCredentials: true })
      .subscribe({
        next: (res) => {
          this.isAnalyzing.set(false);
          if (res.error) {
            this.errorMessage.set(res.error);
          } else {
            this.result.set((res as any).data);
          }
        },
        error: (err) => {
          this.isAnalyzing.set(false);
          this.errorMessage.set(err.error?.error || 'Analysis failed');
        }
      });
  }
}
