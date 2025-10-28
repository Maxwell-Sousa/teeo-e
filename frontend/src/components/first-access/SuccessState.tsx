import { FiCheck } from 'react-icons/fi'

type SuccessStateProps = {
  onContinue?: () => void
}

export function SuccessState({ onContinue }: SuccessStateProps) {
  return (
    <div className="flex flex-col items-start justify-start flex-1 px-8">
      {/* Ícone de sucesso - círculo azul com check branco */}
      <div className="mb-8">
        <div className="w-24 h-24 rounded-full flex items-center justify-center" style={{ backgroundColor: '#2386fa' }}>
          <FiCheck className="text-white" size={48} />
        </div>
      </div>

      {/* Título de sucesso */}
      <div className="text-left mb-8 w-full">
        <h2 className="text-3xl font-bold text-slate-800 mb-4">
          Sua conta já foi ativada!
        </h2>
        <p className="text-lg text-slate-600 leading-relaxed">
          Você pode fazer login diretamente
          <br />
          com sua senha.
        </p>
      </div>

      {/* Botão para continuar - ocupa largura total com margens */}
      <button
        onClick={onContinue}
        className="w-full flex items-center justify-center gap-3 text-lg font-bold py-4 text-white rounded-lg shadow-sm transition hover:opacity-90 focus:outline-none focus:ring-2"
        style={{ 
          backgroundColor: 'var(--primary-blue)',
          '--tw-ring-color': 'var(--primary-blue)'
        } as React.CSSProperties}
      >
        Ir para o login
      </button>
    </div>
  )
}
