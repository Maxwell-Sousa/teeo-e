import { useState, useEffect } from 'react'
import type { FormEvent } from 'react'
import { FiLock, FiEye, FiEyeOff, FiAlertTriangle, FiX, FiCheck } from 'react-icons/fi'
import { api } from '../../../config/api'

type PasswordResetCardProps = {
  onBackToLogin?: () => void
  onSuccess?: () => void
}

export function PasswordResetCard({ onBackToLogin, onSuccess }: PasswordResetCardProps) {
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [hasSubmitted, setHasSubmitted] = useState(false)
  const [hasError, setHasError] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')

  // Carregar token do sessionStorage
  useEffect(() => {
    const token = api.getResetToken()
    if (!token) {
      console.error('Token de reset não encontrado')
    }
  }, [])

  // Validações dos critérios de senha
  const hasMinLength = password.length >= 8
  const hasLetter = /[a-zA-Z]/.test(password)
  const hasNumber = /\d/.test(password)
  const hasSpecialChar = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/.test(password)
  
  const passwordsMatch = password === confirmPassword && confirmPassword.length > 0
  const allCriteriaMet = hasMinLength && hasLetter && hasNumber && hasSpecialChar
  const canSubmit = !isSubmitting && !hasError

  // Função para obter o ícone baseado no estado do critério
  const getCriteriaIcon = (isValid: boolean) => {
    if (!hasSubmitted && password.length === 0) {
      return <FiAlertTriangle className="text-gray-400" size={16} />
    }
    if (hasSubmitted && !isValid) {
      return (
        <div className="w-4 h-4 rounded-full border-2 border-red-500 flex items-center justify-center">
          <FiX className="text-red-500" size={10} />
        </div>
      )
    }
    if (isValid) {
      return (
        <div className="w-4 h-4 rounded-full border-2 border-green-500 flex items-center justify-center">
          <FiCheck className="text-green-500" size={10} />
        </div>
      )
    }
    return <FiAlertTriangle className="text-gray-400" size={16} />
  }

  // Verificar se há erros nos campos
  const hasPasswordError = hasError && (!allCriteriaMet || password.length === 0)
  const hasConfirmPasswordError = hasError && (!passwordsMatch || confirmPassword.length === 0)
  
  // Verificar se os campos estão corretos (para mostrar verde) - apenas após submit
  const isPasswordValid = hasSubmitted && password.length > 0 && allCriteriaMet
  const isConfirmPasswordValid = hasSubmitted && confirmPassword.length > 0 && passwordsMatch

  function handlePasswordChange(value: string) {
    setPassword(value)
    // Resetar erro quando usuário modifica
    if (hasError) {
      setHasError(false)
      setErrorMessage('')
    }
  }

  function handleConfirmPasswordChange(value: string) {
    setConfirmPassword(value)
    // Resetar erro quando usuário modifica
    if (hasError) {
      setHasError(false)
      setErrorMessage('')
    }
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setHasSubmitted(true)
    
    // Primeiro: Verificar se a senha não atende os critérios
    if (!allCriteriaMet || password.length === 0) {
      setHasError(true)
      setErrorMessage('Senha não atende os critérios de segurança!')
      return
    }
    
    // Segundo: Só verificar se as senhas coincidem se os critérios estiverem OK
    if (password !== confirmPassword) {
      setHasError(true)
      setErrorMessage('As senhas não coincidem!')
      return
    }
    
    // Se chegou até aqui, tudo está correto
    setHasError(false)
    setErrorMessage('')
    setIsSubmitting(true)
    
    try {
      const token = api.getResetToken()
      
      if (!token) {
        setHasError(true)
        setErrorMessage('Token de reset não encontrado. Por favor, solicite um novo.')
        setIsSubmitting(false)
        return
      }
      
      // Chamar API para resetar a senha usando o código
      await api.resetPasswordCode(token, password)
      
      // Limpar dados
      api.clearResetToken()
      localStorage.removeItem('password_reset_email')
      
      setIsSubmitting(false)
      onSuccess?.()
    } catch (error: any) {
      setIsSubmitting(false)
      setHasError(true)
      
      if (error.status === 400) {
        setErrorMessage('Token inválido ou expirado. Solicite um novo código.')
      } else {
        setErrorMessage('Erro ao redefinir senha. Tente novamente.')
      }
    }
  }

  return (
    <div className="fixed inset-0 w-full overflow-hidden bg-complex-gradient flex items-center justify-center pl-2 md:pl-6 pr-2 md:pr-6">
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
          <div className="bg-white rounded-2xl p-10 w-auto max-w-2xl">
            {/* Ícone */}
            <div className="flex justify-center mb-8">
              <div
                className="w-20 h-20 rounded-full flex items-center justify-center"
                style={{ backgroundColor: 'var(--primary-blue)' }}
              >
                <FiLock className="text-white" size={36} />
              </div>
            </div>

            {/* Título */}
            <h2 className="text-3xl font-bold text-slate-800 text-center mb-6">
              Redefinição de senha
            </h2>

            {/* Instruções */}
            <p className="text-slate-600 text-lg text-center mb-8">
              Digite a baixo uma nova senha de acesso:
            </p>

            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Mensagem de erro */}
              {hasError && (
                <div className="bg-red-200 rounded-lg px-3 py-2 mb-4">
                  <p className="text-red-600 text-sm font-medium text-center">
                    {errorMessage}
                  </p>
                </div>
              )}

              {/* Campo de Nova Senha */}
              <div>
                <label htmlFor="password" className="block text-sm font-normal text-slate-900 mb-2">
                  Nova Senha
                </label>
                <div className="relative">
                  <span className={`pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 ${
                    hasPasswordError ? 'text-red-500' : isPasswordValid ? 'text-green-500' : 'text-blue-500'
                  }`}>
                    <FiLock size={24} />
                  </span>
                  <input
                    id="password"
                    name="password"
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={(e) => handlePasswordChange(e.target.value)}
                    placeholder="Digite a nova senha aqui..."
                    className={`w-full rounded-lg bg-gray-100 pl-12 pr-10 py-2.5 md:py-3 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 ${
                      hasPasswordError ? 'border-2 border-red-500' : isPasswordValid ? 'border-2 border-green-500' : ''
                    }`}
                    style={{ 
                      '--tw-ring-color': hasPasswordError ? '#ef4444' : isPasswordValid ? '#10b981' : 'var(--primary-blue)',
                      '--tw-border-color': hasPasswordError ? '#ef4444' : isPasswordValid ? '#10b981' : 'var(--primary-blue)'
                    } as React.CSSProperties}
                    onFocus={(e) => {
                      if (hasPasswordError) {
                        e.target.style.borderColor = '#ef4444';
                        e.target.style.boxShadow = '0 0 0 2px rgba(239, 68, 68, 0.2)';
                      } else if (isPasswordValid) {
                        e.target.style.borderColor = '#10b981';
                        e.target.style.boxShadow = '0 0 0 2px rgba(16, 185, 129, 0.2)';
                      } else {
                        e.target.style.borderColor = 'var(--primary-blue)';
                        e.target.style.boxShadow = '0 0 0 2px var(--primary-blue-focus)';
                      }
                    }}
                    onBlur={(e) => {
                      e.target.style.borderColor = '';
                      e.target.style.boxShadow = '';
                    }}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((v) => !v)}
                    className={`absolute inset-y-0 right-0 flex items-center pr-3 hover:opacity-80 ${
                      isPasswordValid ? 'text-green-500' : 'text-blue-500'
                    }`}
                    aria-label={showPassword ? 'Ocultar senha' : 'Mostrar senha'}
                  >
                    {showPassword ? <FiEyeOff size={22} /> : <FiEye size={22} />}
                  </button>
                </div>
              </div>

              {/* Campo de Confirmação de Senha */}
              <div>
                <label htmlFor="confirmPassword" className="block text-sm font-normal text-slate-900 mb-2">
                  Confirmar Nova Senha
                </label>
                <div className="relative">
                  <span className={`pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 ${
                    hasConfirmPasswordError ? 'text-red-500' : isConfirmPasswordValid ? 'text-green-500' : 'text-blue-500'
                  }`}>
                    <FiLock size={24} />
                  </span>
                  <input
                    id="confirmPassword"
                    name="confirmPassword"
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onChange={(e) => handleConfirmPasswordChange(e.target.value)}
                    placeholder="Confirme a senha aqui..."
                    className={`w-full rounded-lg bg-gray-100 pl-12 pr-10 py-2.5 md:py-3 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 ${
                      hasConfirmPasswordError ? 'border-2 border-red-500' : isConfirmPasswordValid ? 'border-2 border-green-500' : ''
                    }`}
                    style={{ 
                      '--tw-ring-color': hasConfirmPasswordError ? '#ef4444' : isConfirmPasswordValid ? '#10b981' : 'var(--primary-blue)',
                      '--tw-border-color': hasConfirmPasswordError ? '#ef4444' : isConfirmPasswordValid ? '#10b981' : 'var(--primary-blue)'
                    } as React.CSSProperties}
                    onFocus={(e) => {
                      if (hasConfirmPasswordError) {
                        e.target.style.borderColor = '#ef4444';
                        e.target.style.boxShadow = '0 0 0 2px rgba(239, 68, 68, 0.2)';
                      } else if (isConfirmPasswordValid) {
                        e.target.style.borderColor = '#10b981';
                        e.target.style.boxShadow = '0 0 0 2px rgba(16, 185, 129, 0.2)';
                      } else {
                        e.target.style.borderColor = 'var(--primary-blue)';
                        e.target.style.boxShadow = '0 0 0 2px var(--primary-blue-focus)';
                      }
                    }}
                    onBlur={(e) => {
                      e.target.style.borderColor = '';
                      e.target.style.boxShadow = '';
                    }}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword((v) => !v)}
                    className={`absolute inset-y-0 right-0 flex items-center pr-3 hover:opacity-80 ${
                      isConfirmPasswordValid ? 'text-green-500' : 'text-blue-500'
                    }`}
                    aria-label={showConfirmPassword ? 'Ocultar senha' : 'Mostrar senha'}
                  >
                    {showConfirmPassword ? <FiEyeOff size={22} /> : <FiEye size={22} />}
                  </button>
                </div>
              </div>

              {/* Critérios de caracteres exigidos */}
              <div>
                <h3 className="text-sm font-normal text-slate-900 mb-2 md:mb-3">
                  Critérios de caracteres exigidos
                </h3>
                <div className="bg-slate-50 rounded-lg p-3 md:p-4 bg-white border">
                  <div className="space-y-1.5 md:space-y-2 text-xs md:text-sm text-slate-800">
                    <div className="flex items-center gap-2">
                      {getCriteriaIcon(hasMinLength)}
                      <span>Conter no mínimo 8 caracteres;</span>
                    </div>
                    <div className="flex items-center gap-2">
                      {getCriteriaIcon(hasLetter)}
                      <span>Incluindo pelo menos uma letra</span>
                    </div>
                    <div className="flex items-center gap-2">
                      {getCriteriaIcon(hasNumber)}
                      <span>Incluindo pelo menos um número</span>
                    </div>
                    <div className="flex items-center gap-2">
                      {getCriteriaIcon(hasSpecialChar)}
                      <span>Incluindo pelo menos um caractere especial (ex: *&%()-=?~)</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Botão */}
              <button
                type="submit"
                disabled={!canSubmit}
                className={`w-full text-base md:text-lg font-bold py-3 md:py-4 px-6 rounded-lg text-white transition focus:outline-none focus:ring-2 ${
                  canSubmit 
                    ? 'hover:opacity-90' 
                    : 'opacity-50 cursor-not-allowed'
                }`}
                style={{ 
                  backgroundColor: canSubmit ? 'var(--primary-blue)' : '#9ca3af',
                  '--tw-ring-color': 'var(--primary-blue)'
                } as React.CSSProperties}
              >
                {isSubmitting ? 'Redefinindo Senha...' : 'Redefinir Senha'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}
