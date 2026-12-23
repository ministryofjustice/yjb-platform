import * as cheerio from 'cheerio'
import { OutputCalculation } from '../../types/outputCalculation'
import createNunjucksTestSetup from '../../testutils/nunjucksSetup'
import { sampleCalculationResult, breakdownObj, termDates, resultDates, periods } from '../../testutils/sampleObjects'
import { CalculationBreakdownInputData } from '../../routes/calculate'

const env = createNunjucksTestSetup()
const renderWithCheerio = (context = {}) => cheerio.load(env.render('pages/calculation-breakdown.njk', context))

describe('Sentence calculation results page', () => {
  describe('content', () => {
    it('renders the title', () => {
      const cheerioPage = renderWithCheerio()
      expect(cheerioPage('title').text()).toBe('Youth Justice Platform - Sentence calculation results')
    })

    it('renders the page headings', () => {
      const cheerioPage = renderWithCheerio()
      expect(cheerioPage('h1').text()).toBe('Sentence calculation results')
    })
  })

  describe('navigation', () => {
    it('renders a back button pointing to the calculation page', () => {
      const cheerioPage = renderWithCheerio()
      const button = cheerioPage('.govuk-back-link')
      expect(button.text()).toBe('Back')
      expect(button.prop('href')).toContain('/calculate?')
    })

    it('passes the submitted form data to the back button', () => {
      const parsedInput: CalculationBreakdownInputData = {
        taggedBailDays: 44,
        erdEligible: true,
        sentenceLengthMonths: 22,
        sentenceDate: new Date(Date.UTC(2033, 0, 22)),
        sentenceDateString: '22 January 2033',
        sentenceDateBtnStr: '2033-01-22',
        remandStartDate: new Date(Date.UTC(2032, 11, 20)),
        remandStartDateString: '20 December 2032',
        remandStartDateBtnStr: '2032-12-20',
        erdEligibility: 'Eligible',
      }
      const cheerioPage = renderWithCheerio({ inputData: parsedInput })
      const button = cheerioPage('.govuk-back-link')
      expect(button.prop('href')).toContain(`remandStartDate=2032-12-20`)
      expect(button.prop('href')).toContain(`taggedBailDays=${parsedInput.taggedBailDays}`)
      expect(button.prop('href')).toContain(`sentenceLengthMonths=${parsedInput.sentenceLengthMonths}`)
      expect(button.prop('href')).toContain(`sentenceDate=2033-01-22`)
      expect(button.prop('href')).toContain(`erdEligible=true`)
    })

    it('includes a Start a new calculation button', () => {
      const cheerioPage = renderWithCheerio()
      const link = cheerioPage('#new-calculation-link-b')
      expect(link.text()).toBe('Start a new DTO calculation')
      expect(link.prop('href')).toBe('/calculate')
    })
  })

  describe('data', () => {
    const expectedCalcValues: string[][] = [
      ['Term length', '11 months (334 days)'],
      ['Custodial period', '167 days'],
      ['MTD', 'Saturday 2026-12-12'],
      ['Remand period', '15 days'],
      ['SLED', 'Thursday 2027-05-13'],
      ['Final MTD', 'Friday 2026-11-27'],
      ['LTD', 'Sunday 2026-12-27'],
      ['ETD', 'Tuesday 2026-10-27'],
      ['ERD', 'Tuesday 2026-10-27'],
    ]

    // each breakdown row is shown on two lines: the date or period, then how it was worked out
    const expectedBreakdownLines: [string, string[]][] = [
      ['Term length', ['11 months (334 days)', 'from 29 June 2026 to 13 May 2027']],
      ['Custodial period', ['167 days', 'Term length (334) / 2']],
      ['Remand period', ['15 days', '14 June 2026 to 28 June 2026']],
      [
        'MTD',
        ['Saturday, 12 December 2026', '167 days (custodial period) from the beginning of the sentence (29 June 2026)'],
      ],
      ['SLED', ['Thursday, 13 May 2027', '28 May 2027 minus 15 days']],
      ['Final MTD', ['Friday, 27 November 2026', '12 December 2026 minus 15 days']],
      ['ETD', ['Tuesday, 27 October 2026', '1 month away from the MTD for DTOs with terms from 8 to 18 months']],
      ['LTD', ['Sunday, 27 December 2026', '1 month away from the MTD for DTOs with terms from 8 to 18 months']],
      ['ERD', ['Tuesday, 27 October 2026', '1 month away from the MTD for DTOs with terms from 8 to 18 months']],
    ]

    describe('What you told us section', () => {
      const parsedInput: CalculationBreakdownInputData = {
        taggedBailDays: 44,
        erdEligible: true,
        sentenceLengthMonths: 22,
        sentenceDate: new Date(Date.UTC(2033, 0, 22)),
        sentenceDateString: '22 January 2033',
        sentenceDateBtnStr: '2033-01-22',
        remandStartDate: new Date(Date.UTC(2032, 11, 20)),
        remandStartDateString: '20 December 2032',
        remandStartDateBtnStr: '2032-12-20',
        erdEligibility: 'Eligible',
      }

      it('renders the panel', () => {
        const cheerioPage = renderWithCheerio()
        expect(cheerioPage('.govuk-summary-card').text()).toContain('What you told us')
      })

      it('renders the sentence date', () => {
        const cheerioPage = renderWithCheerio({ inputData: parsedInput })
        expect(cheerioPage('.govuk-summary-card').text()).toContain('Sentence date')
        expect(cheerioPage('.govuk-summary-card').text()).toContain(parsedInput.sentenceDateString)
      })

      it('renders the sentence length', () => {
        const cheerioPage = renderWithCheerio({ inputData: parsedInput })
        expect(cheerioPage('.govuk-summary-card').text()).toContain('Sentence length')
        expect(cheerioPage('.govuk-summary-card').text()).toContain(`${parsedInput.sentenceLengthMonths} months`)
      })

      it('renders the remand date', () => {
        const cheerioPage = renderWithCheerio({ inputData: parsedInput })
        expect(cheerioPage('.govuk-summary-card').text()).toContain('Remand start date')
        expect(cheerioPage('.govuk-summary-card').text()).toContain(parsedInput.remandStartDateString)
      })

      it('renders 0 for the remand start date when none was given', () => {
        const noRemand: CalculationBreakdownInputData = {
          ...parsedInput,
          remandStartDate: undefined,
          remandStartDateString: undefined,
          remandStartDateBtnStr: '',
        }
        const cheerioPage = renderWithCheerio({ inputData: noRemand })

        const remandRow = cheerioPage('.govuk-summary-card .govuk-summary-list__row').filter((_, row) =>
          cheerioPage(row).find('.govuk-summary-list__key').text().includes('Remand start date'),
        )
        expect(remandRow.find('.govuk-summary-list__value').text().trim()).toBe('0')
      })

      it('renders the tagged bail days', () => {
        const cheerioPage = renderWithCheerio({ inputData: parsedInput })
        expect(cheerioPage('.govuk-summary-card').text()).toContain('Days spent on tagged bail')
        expect(cheerioPage('.govuk-summary-card').text()).toContain(parsedInput.taggedBailDays.toString())
      })

      it.each(['Eligible', 'Not Eligible'])('renders the ERD eligibility answer "%s"', (erdEligibility: string) => {
        const cheerioPage = renderWithCheerio({ inputData: { ...parsedInput, erdEligibility } })

        const erdRow = cheerioPage('.govuk-summary-card .govuk-summary-list__row').filter((_, row) =>
          cheerioPage(row).find('.govuk-summary-list__key').text().includes('Eligibility for early release'),
        )
        expect(erdRow.find('.govuk-summary-list__value').text().trim()).toBe(erdEligibility)
      })

      it('renders appropriate Edit link', () => {
        const cheerioPage = renderWithCheerio({ inputData: parsedInput })
        const changeAnswersLink = cheerioPage('.govuk-summary-card .govuk-summary-card__actions .govuk-link')
        expect(changeAnswersLink.prop('href')).toContain(`remandStartDate=2032-12-20`)
        expect(changeAnswersLink.prop('href')).toContain(`taggedBailDays=${parsedInput.taggedBailDays}`)
        expect(changeAnswersLink.prop('href')).toContain(`sentenceLengthMonths=${parsedInput.sentenceLengthMonths}`)
        expect(changeAnswersLink.prop('href')).toContain(`sentenceDate=2033-01-22`)
        expect(changeAnswersLink.prop('href')).toContain(`erdEligible=true`)
      })
    })

    describe('Calculation outputs B', () => {
      const calculationResult: OutputCalculation = sampleCalculationResult
      const cheerioPage = renderWithCheerio({ calculationResult, breakdownObj, termDates, resultDates, periods })

      const calculationDataRows: Record<string, string> = {}
      cheerioPage('#calculation-results-tab .govuk-summary-list__row').each((_, el) => {
        const key = cheerioPage(el).find('.govuk-summary-list__key').text().trim()
        calculationDataRows[key] = cheerioPage(el).find('.govuk-summary-list__value').text().trim()
      })

      // the text of each line in each breakdown row, by the row's key
      const breakdownLines: Record<string, string[]> = {}
      cheerioPage('#results-breakdown-tab .govuk-summary-list__row').each((_, el) => {
        // some keys have a tagline under them - the row's key is the text without it
        const keyElement = cheerioPage(el).find('.govuk-summary-list__key').clone()
        keyElement.find('.govuk-hint').remove()
        const key = keyElement.text().trim()
        breakdownLines[key] = cheerioPage(el)
          .find('.govuk-summary-list__value .govuk-\\!-display-block')
          .toArray()
          .map(line => cheerioPage(line).text().trim())
      })

      it.each(expectedCalcValues)('correctly renders the calculation result for %s', (key: string, value: string) => {
        expect(calculationDataRows).toMatchObject({
          [key]: expect.stringContaining(value),
        })
      })

      it.each([
        ['MTD', 'Mid Term Date'],
        ['SLED', 'Sentence and Licence Expiry Date'],
        ['ETD', 'Early Transfer Date'],
        ['LTD', 'Late Transfer Date'],
        ['ERD', 'Early Release Date'],
      ])('shows the tagline "%s" under the %s key', (key: string, tagline: string) => {
        const keyElement = cheerioPage('#results-breakdown-tab .govuk-summary-list__key').filter((_, el) =>
          cheerioPage(el).text().trim().startsWith(key),
        )
        expect(keyElement.find('.govuk-hint').text().trim()).toBe(tagline)
      })

      it.each(expectedBreakdownLines)('renders the %s breakdown on two lines', (key: string, lines: string[]) => {
        expect(breakdownLines[key]).toEqual(lines)
      })

      it('renders only the message for the ERD when the child is not eligible for early release', () => {
        const notEligiblePage = renderWithCheerio({
          calculationResult,
          breakdownObj: { ...breakdownObj, erdDate: '', erdBreakdown: 'Not eligible for early release' },
          termDates,
          resultDates: { ...resultDates, erd: 'Not eligible for early release' },
          periods,
        })

        const rowFor = (tabId: string) =>
          notEligiblePage(`${tabId} .govuk-summary-list__row`).filter((_, row) =>
            notEligiblePage(row).find('.govuk-summary-list__key').text().trim().startsWith('ERD'),
          )
        expect(rowFor('#calculation-results-tab').find('.govuk-summary-list__value').text().trim()).toBe(
          'Not eligible for early release',
        )
        expect(
          rowFor('#results-breakdown-tab')
            .find('.govuk-summary-list__value .govuk-\\!-display-block')
            .toArray()
            .map(line => notEligiblePage(line).text().trim()),
        ).toEqual(['Not eligible for early release'])
      })
    })
  })
})
