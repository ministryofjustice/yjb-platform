import { RestClient } from '@ministryofjustice/hmpps-rest-client'
import { InputSentences } from '@yjb-platform/shared-types'
import { OutputCalculation } from '../types/outputCalculation'
import logger from '../../logger'
import config from '../config'

export default class YjbApiClient extends RestClient {
  constructor() {
    super('yjb-api', config.apis.yjbApi, logger, { getToken: async () => '' })
  }

  async getTestApiData() {
    return this.get({ path: '/test-api' })
  }

  async calculateDtoSentence(payload: InputSentences): Promise<OutputCalculation> {
    const result: Promise<OutputCalculation> = this.post(
      { path: '/calculations', data: payload },
      config.apis.yjbApi.token || undefined,
    )

    return result
  }
}
