import { useState, useEffect } from 'react'
import type { FormEvent } from 'react'
import { FiLock, FiCheck, FiX } from 'react-icons/fi'
import { api } from '../../../config/api'

type EmailVerificationCardProps = {
  onBackToLogin?: () => void
  onSuccess?: () => void
  email?: string
}

export function EmailVerificationCard({ onBackToLogin, onSuccess, email = '' }: EmailVerificationCardProps) {
  const [code, setCode] = useState(['', '', '', '', '', ''])
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [hasError, setHasError] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')
  const [isCodeExpired, setIsCodeExpired] = useState(false)
  const [userEmail, setUserEmail] = useState(email)
  const [showSuccessBanner, setShowSuccessBanner] = useState(true)

  // Carregar email do localStorage
  useEffect(() => {
    const savedEmail = localStorage.getItem('password_reset_email') || email
    setUserEmail(savedEmail)
  }, [email])

  // Banner desaparece automaticamente após 5 segundos
  useEffect(() => {
    if (showSuccessBanner) {
      const timer = setTimeout(() => {
        setShowSuccessBanner(false)
      }, 5000)

      return () => clearTimeout(timer)
    }
  }, [showSuccessBanner])

  const handleCloseBanner = () => {
    setShowSuccessBanner(false)
  }

  const handleCodeChange = (index: number, value: string) => {
    // Aceitar letras (maiúsculas ou minúsculas) e números, limitar a 1 caractere
    if (value.length > 1) return
    // Permitir letras (a-z, A-Z) e números (0-9)
    if (!/^[a-zA-Z0-9]*$/.test(value)) return

    const newCode = [...code]
    newCode[index] = value.toUpperCase() // Forçar maiúsculas
    setCode(newCode)
    setHasError(false)
    setErrorMessage('')
    setIsCodeExpired(false)

    // Auto-focus no próximo campo
    if (value && index < 5) {
      const nextInput = document.getElementById(`code-${index + 1}`)
      nextInput?.focus()
    }
  }

  const handleKeyDown = (index: number, e: React.KeyboardEvent) => {
    // Voltar para o campo anterior ao pressionar Backspace
    if (e.key === 'Backspace' && !code[index] && index > 0) {
      const prevInput = document.getElementById(`code-${index - 1}`)
      prevInput?.focus()
    }
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    const fullCode = code.join('')
    
    if (fullCode.length !== 6) return
    
    setIsSubmitting(true)
    
    try {
      // Verificar código com a API
      const response = await api.verifyResetCode(fullCode)
      
      if (response.valid) {
        // Armazenar código para usar no reset
        api.setResetToken(fullCode)
        
        setHasError(false)
        setErrorMessage('')
        setIsSubmitting(false)
        
        onSuccess?.()
      } else {
        setHasError(true)
        setErrorMessage(response.error || 'Código inválido')
        setIsCodeExpired(true)
        setIsSubmitting(false)
      }
    } catch (error: any) {
      setIsSubmitting(false)
      setHasError(true)
      
      if (error.status === 400) {
        setErrorMessage('Código inválido ou expirado')
        setIsCodeExpired(true)
      } else {
        setErrorMessage('Erro ao verificar código')
      }
    }
  }

  async function handleResendCode() {
    try {
      // Reenviar código de recuperação
      await api.forgotPassword(userEmail)
    } catch (error) {
      // Silently handle error
    }
  }

  const canSubmit = !isSubmitting && !hasError

  return (
    <div className="fixed inset-0 w-full overflow-hidden bg-complex-gradient flex items-center justify-center pl-2 md:pl-6 pr-2 md:pr-6">
      {/* Success Banner - Fixed to viewport */}
      {showSuccessBanner && (
        <div className="fixed top-4 right-4 z-50 animate-slide-down">
          <div className="rounded-lg shadow-lg px-6 py-4 min-w-[480px]" style={{ backgroundColor: '#00e78b' }}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3 flex-1">
                <div className="w-12 h-12 rounded-full bg-white flex items-center justify-center flex-shrink-0 mt-0.5">
                  <FiCheck size={20} className="text-green-500" />
                </div>
                <div className="flex-1">
                  <p className="font-bold text-lg text-white">Código enviado!</p>
                  <p className="text-sm font-bold mt-1 text-white opacity-100">
                    Verifique a caixa de e-mail e siga o passo a passo.
                  </p>
                </div>
              </div>
              <button
                onClick={handleCloseBanner}
                className="flex-shrink-0 hover:bg-white/20 rounded-full p-1 transition-colors"
                aria-label="Fechar"
              >
                <FiX size={20} className="text-white" />
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="w-full max-w-7xl">
        {/* LOGO MELCE */}
        <div className="absolute top-10 left-10">
          <img
            src="/MELCE_LOGO.png"
            alt="MELCE"
            className="h-[48px] w-auto"
          />
        </div>

        {/* Botão Voltar ao Login */}
        <button
          onClick={onBackToLogin}
          className="fixed top-8 right-8 rounded-lg bg-[#343434] text-white px-10 py-2 text-md font-bold hover:opacity-90"
        >
          Voltar ao login
        </button>

        {/* Card Principal */}
        <div className="flex items-center justify-center min-h-screen">
          <div className="bg-white rounded-2xl p-10 w-auto ">
            {/* Ícone */}
            <div className="flex justify-start mb-8">
              <div
                className="w-20 h-20 rounded-full flex items-center justify-center"
                style={{ backgroundColor: 'var(--primary-blue)' }}
              >
                <FiLock className="text-white" size={36} />
              </div>
            </div>

            {/* Título */}
            <h2 className="text-3xl font-bold text-slate-800 text-left mb-6">
              Verificação de e-mail
            </h2>

            {/* Instruções */}
            <p className="text-slate-800 text-left text-[1.4rem] mb-3 text-lg">
              Digite o código de 6 dígitos que<br />
              enviamos para o seu e-mail:
            </p>
            
            {/* Mensagem de erro */}
            {hasError && (
              <div className="bg-red-200 rounded-lg px-3 py-2 mb-4">
                <p className="text-red-600 text-sm font-medium text-center">
                  {errorMessage}
                </p>
              </div>
            )}
            
            <p className="text-slate-800 text-sm text-left mb-2 mt-4">
              Insira o código de confirmação recebida
            </p>

            {/* Formulário */}
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Campos de código */}
              <div className="flex justify-start gap-5">
                {code.map((digit, index) => (
                  <input
                    key={index}
                    id={`code-${index}`}
                    type="text"
                    inputMode="text"
                    maxLength={1}
                    value={digit}
                    placeholder="0"
                    onChange={(e) => handleCodeChange(index, e.target.value)}
                    onKeyDown={(e) => handleKeyDown(index, e)}
                    className={`w-16 h-20 text-center text-2xl font-bold rounded-lg transition-colors ${
                      hasError 
                        ? 'border-2 border-red-500 bg-gray-50' 
                        : 'bg-gray-50'
                    } focus:outline-none focus:ring-2 focus:ring-blue-500`}
                    style={{
                      '--tw-ring-color': 'var(--primary-blue)'
                    } as React.CSSProperties}
                  />
                ))}
              </div>

              {/* Email de confirmação */}
              <p className="text-slate-600 text-base text-left">
                Enviamos seu código para <span className="font-medium">{userEmail}</span>
              </p>

              {/* Botões */}
              <div className="flex gap-4" style={{ width: '484px' }}>
                <button
                  type="button"
                  onClick={handleResendCode}
                  disabled={!isCodeExpired}
                  className={`flex-1 py-3 px-4 border-2 rounded-lg font-medium transition-colors ${
                    isCodeExpired
                      ? 'border-gray-300 text-gray-700 hover:bg-gray-50'
                      : 'border-gray-200 text-gray-400 cursor-not-allowed'
                  }`}
                >
                  Reenviar código
                </button>
                <button
                  type="submit"
                  disabled={!canSubmit}
                  className={`flex-1 py-3 px-4 rounded-lg font-medium text-white transition-colors ${
                    canSubmit
                      ? 'hover:opacity-90'
                      : 'opacity-30 cursor-not-allowed'
                  }`}
                  style={{ 
                    backgroundColor: canSubmit ? 'var(--primary-blue)' : 'var(--primary-blue)'
                  }}
                >
                  {isSubmitting ? (
                    <div className="flex items-center justify-center">
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    </div>
                  ) : (
                    'Confirmar'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}
