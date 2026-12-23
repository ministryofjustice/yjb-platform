import { CalculatedTerm, finalDatesObj, transferDatesObj } from '@yjb-platform/shared-types'

// the calculation result as the backend returns it - dates arrive as ISO date strings over JSON

export type RemandPeriod = {
  startDate: Date
  endDate: Date
  days: number
}

export type CalculationAdjustments = {
  // null when the child was not on remand
  remand: RemandPeriod | null
  taggedBailDays: number
}

export type EffectiveDates = {
  totalNumberOfRemandAndTaggedBailDays: number
  sled: finalDatesObj
  mtd: finalDatesObj
  TUSED: Date | null
}

export type OutputCalculation = {
  calculatedTerms: CalculatedTerm[]
  adjustments: CalculationAdjustments
  effectiveDates: EffectiveDates
  etd: transferDatesObj
  ltd: transferDatesObj
  // the ETD for a child eligible for early release, otherwise no date and not_eligible
  erd: transferDatesObj
  unusedAdjustmentDays: number
}
