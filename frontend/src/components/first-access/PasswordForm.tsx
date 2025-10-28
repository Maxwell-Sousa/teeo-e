import { useState } from 'react'
import type { FormEvent } from 'react'
import { FiLock, FiEye, FiEyeOff, FiAlertTriangle, FiX, FiCheck } from 'react-icons/fi'
import { api } from '../../config/api'

type PasswordFormProps = {
  onSuccess: () => void
}

export function PasswordForm({ onSuccess }: PasswordFormProps) {
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [hasSubmitted, setHasSubmitted] = useState(false)
  const [apiError, setApiError] = useState<string | null>(null)

  // Validações dos critérios de senha (mín. 8 caracteres)
  const hasMinLength = password.length >= 8
  const hasLetter = /[a-zA-Z]/.test(password)
  const hasNumber = /\d/.test(password)
  const hasSpecialChar = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/.test(password)
  
  const passwordsMatch = password === confirmPassword && confirmPassword.length > 0
  const allCriteriaMet = hasMinLength && hasLetter && hasNumber && hasSpecialChar
  const canSubmit = !isSubmitting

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
  const hasPasswordCriteriaError = hasSubmitted && (!allCriteriaMet || password.length === 0)
  const hasPasswordMatchError = hasSubmitted && password.length > 0 && confirmPassword.length > 0 && !passwordsMatch
  const hasPasswordError = hasPasswordCriteriaError
  const hasConfirmPasswordError = hasPasswordMatchError || (hasSubmitted && confirmPassword.length === 0)
  
  // Verificar se os campos estão corretos (para mostrar verde) - apenas após submit
  const isPasswordValid = hasSubmitted && password.length > 0 && allCriteriaMet
  const isConfirmPasswordValid = hasSubmitted && confirmPassword.length > 0 && passwordsMatch

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setHasSubmitted(true)
    setApiError(null)
    
    if (!allCriteriaMet || !passwordsMatch || !canSubmit) return
    
    setIsSubmitting(true)
    
    try {
      // Chamar API para alterar a senha
      await api.changePassword(password)
      
      // Sucesso - chamar callback
      onSuccess()
    } catch (error: any) {
      setIsSubmitting(false)
      
      // Extrair mensagem de erro do backend
      let errorMessage = 'Erro ao alterar senha. Tente novamente.'
      
      if (error.data && error.data.detail) {
        // FastAPI retorna {detail: [...]} para erros de validação
        const detail = error.data.detail
        if (Array.isArray(detail) && detail.length > 0) {
          errorMessage = detail[0].msg || detail[0]
        } else if (typeof detail === 'string') {
          errorMessage = detail
        }
      } else if (error.message && error.message !== 'Not authenticated') {
        errorMessage = error.message
      }
      
      setApiError(errorMessage)
    }
  }

  return (
    <div className="flex flex-col items-start justify-start flex-1 px-8 sm:px-8 md:px-8 lg:px-8">
      {/* Ícone do cadeado */}
      <div className="mb-6 md:mb-8 mt-6">
        <div
          className="w-16 h-16 md:w-20 md:h-20 rounded-full flex items-center justify-center transition-colors"
          style={{ 
            backgroundColor: "var(--primary-blue)" 
          }}
        >
          <FiLock className="text-white" size={32} />
        </div>
      </div>

      {/* Título e texto introdutório */}
      <div className="text-left mb-8 md:mb-10">
        <h2 className="text-1xl md:text-2xl font-medium text-slate-800 mb-3 md:mb-4">
          Bem-vindo ao seu primeiro acesso!
        </h2>
        <p className="text-base md:text-xl font-light text-slate-1000 leading-relaxed">
          Antes de prosseguirmos, é necessário definir uma nova senha para sua conta. 
          Por favor, preencha os campos corretamente.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="w-full max-w-2xl space-y-5 md:space-y-4">
        {/* Mensagem de erro da API */}
        {apiError && (
          <div className="bg-red-200 rounded-lg px-3 py-2 mb-4">
            <p className="text-red-600 text-sm font-medium text-center">
              {apiError}
            </p>
          </div>
        )}
        
        {/* Mensagem de erro de validação */}
        {(hasPasswordError || hasConfirmPasswordError) && hasSubmitted && (
          <div className="bg-red-200 rounded-lg px-3 py-2 mb-4">
            <p className="text-red-600 text-sm font-medium text-center">
              {hasPasswordMatchError 
                ? 'As senhas não correspondem' 
                : 'Senha não atende os critérios de segurança'}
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
              (hasPasswordError || hasPasswordMatchError) && hasSubmitted ? 'text-red-500' : isPasswordValid ? 'text-green-500' : 'text-blue-500'
            }`}>
              <FiLock size={24} />
            </span>
            <input
              id="password"
              name="password"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => {
                setPassword(e.target.value)
                setApiError(null)
              }}
              placeholder="Digite a nova senha aqui..."
              className={`w-full rounded-lg bg-gray-100 pl-12 pr-10 py-2.5 md:py-3 text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 ${
                (hasPasswordError || hasPasswordMatchError) && hasSubmitted ? 'border-2 border-red-500' : isPasswordValid ? 'border-2 border-green-500' : ''
              }`}
              style={{ 
                '--tw-ring-color': (hasPasswordError || hasPasswordMatchError) && hasSubmitted ? '#ef4444' : isPasswordValid ? '#10b981' : 'var(--primary-blue)',
                '--tw-border-color': (hasPasswordError || hasPasswordMatchError) && hasSubmitted ? '#ef4444' : isPasswordValid ? '#10b981' : 'var(--primary-blue)'
              } as React.CSSProperties}
              onFocus={(e) => {
                if ((hasPasswordError || hasPasswordMatchError) && hasSubmitted) {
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
                (hasPasswordError || hasPasswordMatchError) && hasSubmitted ? 'text-red-500' : isPasswordValid ? 'text-green-500' : 'text-blue-500'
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
              hasConfirmPasswordError && hasSubmitted ? 'text-red-500' : isConfirmPasswordValid ? 'text-green-500' : 'text-blue-500'
            }`}>
              <FiLock size={24} />
            </span>
            <input
              id="confirmPassword"
              name="confirmPassword"
              type={showConfirmPassword ? 'text' : 'password'}
              value={confirmPassword}
              onChange={(e) => {
                setConfirmPassword(e.target.value)
                setApiError(null)
              }}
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
                hasConfirmPasswordError && hasSubmitted ? 'text-red-500' : isConfirmPasswordValid ? 'text-green-500' : 'text-blue-500'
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
                <span>Conter no mínimo 8 caracteres</span>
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
  )
}
