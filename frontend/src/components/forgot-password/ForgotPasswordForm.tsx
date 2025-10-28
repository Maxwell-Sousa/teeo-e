import { useState } from 'react'
import type { FormEvent } from 'react'
import { FiMail, FiLock } from 'react-icons/fi'
import { api } from '../../config/api'

type ForgotPasswordFormProps = {
  onBackToLogin?: () => void
  onSuccess?: (email: string) => void
}

export function ForgotPasswordForm({ onSuccess }: ForgotPasswordFormProps) {
  const [email, setEmail] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [hasError, setHasError] = useState(false)
  const [hasModifiedAfterError, setHasModifiedAfterError] = useState(false)

  // Verificar se há erro no campo
  const hasEmailError = hasError
  const isButtonDisabled = hasError && !hasModifiedAfterError

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (isSubmitting || isButtonDisabled) return
    
    setIsSubmitting(true)
    setHasModifiedAfterError(false)
    setHasError(false)
    
    try {
      // Chamar API do backend para solicitar reset de senha
      await api.forgotPassword(email)
      
      // Sucesso
      setHasError(false)
      setIsSubmitting(false)
      
      // Salvar email para usar no próximo passo
      localStorage.setItem('password_reset_email', email)
      
      onSuccess?.(email)
    } catch (error: any) {
      setIsSubmitting(false)
      
      // Verificar se é erro 404 (email não encontrado)
      if (error.status === 404) {
        setHasError(true)
      } else {
        // Outros erros
        setHasError(true)
      }
    }
  }

  function handleEmailChange(value: string) {
    setEmail(value)
    
    // Se há erro e o usuário modificou o campo, permitir nova tentativa
    if (hasError) {
      setHasModifiedAfterError(true)
    }
  }

  return (
    <div className="flex flex-col items-start justify-start flex-1 px-8 sm:px-8 md:px-8 lg:px-8">
      {/* Ícone */}
      <div className="mb-6 md:mb-8 mt-6">
        <div
          className="w-16 h-16 md:w-20 md:h-20 rounded-full flex items-center justify-center"
          style={{ backgroundColor: 'var(--primary-blue)' }}
        >
          <FiLock className="text-white" size={32} />
        </div>
      </div>

      {/* Título e descrição */}
      <div className="text-left mb-4 md:mb-4">
        <h2 className="text-1xl md:text-2xl font-medium text-slate-800 mb-3 md:mb-4">Esqueceu a senha?</h2>
        <p className="text-base md:text-xl font-light text-slate-1000 leading-relaxed">
          Insira seu e-mail cadastrado abaixo para receber o código de verificação.
        </p>
      </div>

      {/* Card modular com mensagem de erro */}
      <div className="w-full max-w-2xl">
        {/* Mensagem de erro - sempre presente no layout */}
        <div className={`transition-all duration-300 ease-in-out overflow-hidden ${
          hasError ? 'max-h-20 opacity-100 mb-4' : 'max-h-0 opacity-0 mb-0'
        }`}>
          <div className="bg-red-200 rounded-lg px-3 py-2">
            <p className="text-red-600 text-sm font-medium text-center">
              E-mail não cadastrado no sistema!
            </p>
          </div>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className={`space-y-5 md:space-y-4 ${hasError ? 'pt-2' : ''}`}>
          {/* Campo de E-mail */}
          <div>
            <label htmlFor="email" className="block text-sm font-normal text-slate-900 mb-2">
              E-mail
            </label>
          <div className="relative">
            <span 
              className={`pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 ${
                hasEmailError ? 'text-red-500' : ''
              }`}
              style={{ color: hasEmailError ? '#ef4444' : 'var(--primary-blue)' }}
            >
              <FiMail size={22} />
            </span>
            <input
              id="email"
              name="email"
              type="email"
              value={email}
              onChange={(e) => handleEmailChange(e.target.value)}
              placeholder="Digite seu e-mail aqui..."
              className={`w-full rounded-lg bg-gray-100 pl-12 pr-10 py-3 text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 ${
                hasEmailError ? 'border-2 border-red-500' : ''
              }`}
              style={{ 
                '--tw-ring-color': hasEmailError ? '#ef4444' : 'var(--primary-blue)',
                '--tw-border-color': hasEmailError ? '#ef4444' : 'var(--primary-blue)'
              } as React.CSSProperties}
              onFocus={(e) => {
                e.target.style.borderColor = hasEmailError ? '#ef4444' : 'var(--primary-blue)';
                e.target.style.boxShadow = hasEmailError ? '0 0 0 2px rgba(239, 68, 68, 0.2)' : '0 0 0 2px var(--primary-blue-focus)';
              }}
              onBlur={(e) => {
                e.target.style.borderColor = hasEmailError ? '#ef4444' : '';
                e.target.style.boxShadow = '';
              }}
              required
            />
          </div>
        </div>

        {/* Botão */}
        <button
          type="submit"
          disabled={isSubmitting || !email || isButtonDisabled}
          className={`w-full text-base md:text-lg font-bold py-3 md:py-4 px-6 rounded-lg text-white transition focus:outline-none focus:ring-2 ${
            isSubmitting || !email || isButtonDisabled ? 'opacity-30 cursor-not-allowed' : 'hover:opacity-90'
          } ${hasError ? 'mt-6' : ''}`}
          style={{ 
            backgroundColor: isSubmitting || !email || isButtonDisabled ? 'var(--primary-blue)' : 'var(--primary-blue)',
            '--tw-ring-color': 'var(--primary-blue)'
          } as React.CSSProperties}
        >
          {isSubmitting ? 'Enviando...' : 'Enviar código de recuperação'}
          </button>
        </form>
      </div>

      {/* Voltar ao login movido para App (canto superior direito) */}
    </div>
  )
}


