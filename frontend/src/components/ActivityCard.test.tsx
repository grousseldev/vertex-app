// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import type { Trace } from "../api/traces/types"
import { ActivityCard } from './ActivityCard'

afterEach(cleanup)

const trace: Trace = {
  id: 1,
  name: 'Bastille avant le boulot',
  sportType: 'Run',
  distanceM: 7170.8,
  movingTimeS: 2639,
  elevationGainM: 277.7,
  startDate: '2026-11-04T09:55:14+00:00',
  polyline: null,
}

const props = {
  isSelected: false,
  isHovered: false,
  onSelect: () => {},
  onHover: () => {},
}

it("affiche les informations d'une activité", () => {
  render(<ActivityCard {...props} trace={trace} />)

  expect(screen.getByText('Bastille avant le boulot')).toBeDefined()
  expect(screen.getByText('Course à pied')).toBeDefined()
  expect(screen.getByText('7,2 km')).toBeDefined()
  expect(screen.getByText('43 min')).toBeDefined()
  expect(screen.getByText('D+ 278 m')).toBeDefined()
})

it('masque la distance et le dénivelé à 0', () => {
  render(<ActivityCard {...props} trace={{ ...trace, distanceM: 0, elevationGainM: 0 }} />)

  expect(screen.queryByText(/\bkm\b/)).toBeNull()
  expect(screen.queryByText(/D\+/)).toBeNull()
  expect(screen.getByText('43 min')).toBeDefined()
})
