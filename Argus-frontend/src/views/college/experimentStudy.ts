import { computeModel, pluginFor, modelValues, type Model } from './models'
export type StudySnapshot = {
  id: string
  title: string
  kind: string
  expression?: string
  parameters: Record<string, number>
  metrics: Record<string, string | number>
  model?: Model
}
export function builtinSnapshot(model: Model): StudySnapshot {
  const plugin = pluginFor(model)
  return {
    id: crypto.randomUUID(),
    title: new Date().toLocaleTimeString(),
    kind: model.kind,
    expression: model.kind === 'formula' ? model.expression : undefined,
    parameters: Object.fromEntries(
      plugin.parameterSchema.map((p, i) => [
        p.name + (p.unit ? ' / ' + p.unit : ''),
        modelValues(model)[i]!,
      ]),
    ),
    metrics: { ...computeModel(model).metrics },
    model: JSON.parse(JSON.stringify(model)),
  }
}
export function comparable(a: StudySnapshot, b: StudySnapshot) {
  return a.kind === b.kind && (a.kind !== 'formula' || a.expression === b.expression)
}
