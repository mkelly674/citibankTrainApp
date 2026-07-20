import { describe, test, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import src/components/Footer/Footer from './src/components/Footer/Footer';

describe('<src/components/Footer/Footer />', () => {
  test('should mount', () => {
    render(<src/components/Footer/Footer />);

    const srcComponentsFooterFooter = screen.getByTestId('src/components/Footer/Footer');

    expect(srcComponentsFooterFooter).toBeInTheDocument();
  });
});
