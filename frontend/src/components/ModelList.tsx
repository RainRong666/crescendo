import type { ModelInfo } from '../api/types'

interface ModelListProps {
  models: ModelInfo[]
}

//这是react组件，因为这里代码中有HTML的代码形式

export function ModelList({ models }: ModelListProps) {
  if (models.length === 0) {
    return <p className="status-message">当前没有可用模型。</p>
  }

  return (
    <ul className="model-list">
      {models.map((model) => (
        //li表示list
        <li className="model-item" key={model.id}>
          <strong>{model.id}</strong>
          <span>{model.huggingface_id}</span>
        </li>
      ))}
    </ul>
  )
}