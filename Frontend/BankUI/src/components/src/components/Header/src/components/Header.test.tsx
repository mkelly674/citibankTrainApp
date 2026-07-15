import { describe, test, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import src/components/Header from './src/components/Header';

describe('<src/components/Header />', () => {
  test('should mount', () => {
    render(<src/components/Header />);

    const srcComponentsHeader = screen.getByTestId('src/components/Header');

    expect(srcComponentsHeader).toBeInTheDocument();
  });
});
