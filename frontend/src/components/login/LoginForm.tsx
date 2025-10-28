import { useState, useEffect } from 'react'
import type { FormEvent } from 'react'
import { FiMail, FiLock, FiEye, FiEyeOff, FiX, FiCheck } from 'react-icons/fi'
import { api } from '../../config/api'

type LoginFormProps = {
  onSubmit?: (data: { email: string; password: string; remember: boolean }) => void
  onForgotPassword?: () => void
}

type LoginError = 'invalid-credentials' | 'invalid-email' | 'rate-limit' | null

export function LoginForm({ onSubmit, onForgotPassword }: LoginFormProps) {
  // Carregar email salvo do localStorage ao montar o componente
  const [email, setEmail] = useState(() => {
    const savedEmail = localStorage.getItem('remembered_email')
    return savedEmail || ''
  })
  const [password, setPassword] = useState('')
  const [remember, setRemember] = useState(() => {
    const savedRemember = localStorage.getItem('remember_me')
    return savedRemember === 'true'
  })
  const [showPassword, setShowPassword] = useState(false)
  const [loginError, setLoginError] = useState<LoginError>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [hasModifiedAfterError, setHasModifiedAfterError] = useState(false)

  // Salvar estado do "lembrar" no localStorage quando o toggle mudar
  useEffect(() => {
    localStorage.setItem('remember_me', String(remember))
  }, [remember])

  // Verificar se há erros nos campos
  const hasEmailError = loginError === 'invalid-credentials' || loginError === 'invalid-email'
  const hasPasswordError = loginError === 'invalid-credentials'
  const isButtonDisabled = loginError && !hasModifiedAfterError

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (isButtonDisabled) return
    
    setIsSubmitting(true)
    setHasModifiedAfterError(false)
    
    try {
      await api.login(email, password)
      
      // Login successful
      setLoginError(null)
      setIsSubmitting(false)
      
      // Salvar ou remover email baseado no estado de "lembrar"
      if (remember) {
        localStorage.setItem('remembered_email', email)
      } else {
        // Se desmarcou "lembrar", remover email salvo
        localStorage.removeItem('remembered_email')
      }
      
      // Call onSubmit callback if provided
      onSubmit?.({ email, password, remember })
    } catch (error: any) {
      setIsSubmitting(false)
      
      // Handle network/CORS errors
      if (error.message && error.message.includes('NetworkError')) {
        alert('Erro de CORS: Por favor, configure o CORS no backend. Verifique o console para mais detalhes.')
        setLoginError('invalid-credentials')
        return
      }
      
      // Handle different error types based on status code
      if (error.status === 401 || error.status === 400) {
        // Invalid credentials
        setLoginError('invalid-credentials')
      } else if (error.status === 422) {
        // Validation error (e.g., invalid email format)
        setLoginError('invalid-email')
      } else if (error.status === 429) {
        // Rate limit error
        setLoginError('rate-limit')
      } else {
        // Generic error
        setLoginError('invalid-credentials')
      }
    }
  }

  function handleFieldChange(field: 'email' | 'password', value: string) {
    if (field === 'email') {
      setEmail(value)
    } else {
      setPassword(value)
    }
    
    // Se há erro e o usuário modificou algum campo, permitir nova tentativa
    if (loginError) {
      setHasModifiedAfterError(true)
    }
  }

  // Função para obter a mensagem de erro
  const getErrorMessage = () => {
    switch (loginError) {
      case 'invalid-credentials':
        return 'Email ou senha inválidos'
      case 'invalid-email':
        return 'E-mail inválido'
      case 'rate-limit':
        return 'Você excedeu o limite de tentativas. Tente novamente em 3 minutos.'
      default:
        return null
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="flex flex-col justify-center gap-6 pl-16 pr-16 mb-8 text-left"
    >
      {/* Mensagem de erro */}
      {loginError && (
        <div className="bg-red-200 rounded-lg px-3 py-2 mb-2">
          <p className="text-red-600 text-sm font-medium text-center">
            {getErrorMessage()}
          </p>
        </div>
      )}

      {/* Campo de E-mail */}
      <div>
        <label htmlFor="email" className="block text-sm font-medium text-slate-700 mb-2">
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
            onChange={(e) => handleFieldChange('email', e.target.value)}
            placeholder="Digite seu e-mail aqui..."
            className={`w-full rounded-lg bg-white pl-12 pr-10 py-3 text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 ${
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

      {/* Campo de Senha */}
      <div>
        <label htmlFor="password" className="block text-sm font-medium text-slate-700 mb-2">
          Senha
        </label>
        <div className="relative">
          <span 
            className={`pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3 ${
              hasPasswordError ? 'text-red-500' : ''
            }`}
            style={{ color: hasPasswordError ? '#ef4444' : 'var(--primary-blue)' }}
          >
            <FiLock size={22} />
          </span>
          <input
            id="password"
            name="password"
            type={showPassword ? 'text' : 'password'}
            value={password}
            onChange={(e) => handleFieldChange('password', e.target.value)}
            placeholder="Digite sua senha aqui..."
            className={`w-full rounded-lg bg-white pl-12 pr-10 py-3 text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 ${
              hasPasswordError ? 'border-2 border-red-500' : ''
            }`}
            style={{ 
              '--tw-ring-color': hasPasswordError ? '#ef4444' : 'var(--primary-blue)',
              '--tw-border-color': hasPasswordError ? '#ef4444' : 'var(--primary-blue)'
            } as React.CSSProperties}
            onFocus={(e) => {
              e.target.style.borderColor = hasPasswordError ? '#ef4444' : 'var(--primary-blue)';
              e.target.style.boxShadow = hasPasswordError ? '0 0 0 2px rgba(239, 68, 68, 0.2)' : '0 0 0 2px var(--primary-blue-focus)';
            }}
            onBlur={(e) => {
              e.target.style.borderColor = hasPasswordError ? '#ef4444' : '';
              e.target.style.boxShadow = '';
            }}
            required
          />
          <button
            type="button"
            onClick={() => setShowPassword((v) => !v)}
            className="absolute inset-y-0 right-0 flex items-center pr-3 hover:opacity-80"
            style={{ color: 'var(--primary-blue)' }}
            aria-label={showPassword ? 'Ocultar senha' : 'Mostrar senha'}
          >
            {showPassword ? <FiEyeOff size={22} /> : <FiEye size={22} />}
          </button>
        </div>
      </div>

      {/* Toggle "Lembrar acesso" */}
      <div className="flex items-center justify-between">
        <label htmlFor="remember" className="flex items-center gap-3 text-sm text-slate-700 cursor-pointer select-none">
          <div
            onClick={() => setRemember(!remember)}
            className="relative inline-flex h-6 w-11 items-center rounded-full transition-colors duration-300"
            style={{ 
              backgroundColor: remember ? 'var(--toggle-green-bg)' : 'var(--toggle-gray-bg)' 
            }}
          >
            <span
              className={`inline-flex h-4 w-4 transform rounded-full bg-white transition-transform duration-300 items-center justify-center ${
                remember ? 'translate-x-6' : 'translate-x-1'
              }`}
            >
              {remember ? (
                <FiCheck className="text-xs" style={{ color: 'var(--toggle-green)' }} />
              ) : (
                <FiX className="text-xs" style={{ color: 'var(--toggle-gray)' }} />
              )}
            </span>
          </div>
          Lembrar acesso
        </label>
      </div>

      {/* Botão */}
      <button
        type="submit"
        disabled={isButtonDisabled || isSubmitting || !email || !password}
        className={`text-lg inline-flex w-full items-center justify-center rounded-lg px-4 py-3 font-medium text-white shadow-sm transition focus:outline-none focus:ring-2 ${
          isButtonDisabled || isSubmitting || !email || !password
            ? 'opacity-50 cursor-not-allowed'
            : 'hover:opacity-90'
        }`}
        style={{ 
          backgroundColor: isButtonDisabled || isSubmitting || !email || !password ? 'var(--primary-blue)' : 'var(--primary-blue)',
          '--tw-ring-color': 'var(--primary-blue)'
        } as React.CSSProperties}
      >
        {isSubmitting ? (
          <div className="flex items-center justify-center">
            <div className="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
          </div>
        ) : (
          'Fazer Login'
        )}
      </button>

      {/* Link "Esqueci minha senha" */}
      <div className="text-center mt-4">
        <button
          type="button"
          onClick={onForgotPassword}
          className="text-lg hover:underline"
          style={{ color: 'var(--primary-blue)' }}
        >
          Esqueci minha senha
        </button>
      </div>
    </form>
  )
}
