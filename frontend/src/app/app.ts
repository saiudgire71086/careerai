import { Component, inject, signal } from '@angular/core';
import { Router, RouterOutlet, RouterLink } from '@angular/router';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App {
  router = inject(Router);

  isLoggedIn() {
    // Basic check: if we are not on login or signup pages, assume we are in the logged-in area
    return !this.router.url.includes('/login') && !this.router.url.includes('/signup');
  }

  logout() {
    this.router.navigate(['/login']);
  }
}
