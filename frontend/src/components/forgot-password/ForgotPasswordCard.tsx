import { useState, useEffect } from 'react'
import { FiCheck, FiX } from 'react-icons/fi'
import { ForgotPasswordForm } from './ForgotPasswordForm.tsx'

type ForgotPasswordCardProps = {
  onBackToLogin?: () => void
  onSuccess?: (email: string) => void
}

export function ForgotPasswordCard({ onBackToLogin, onSuccess }: ForgotPasswordCardProps) {
  const [showSuccessBanner, setShowSuccessBanner] = useState(false)

  useEffect(() => {
    // Banner desaparece automaticamente após 5 segundos
    if (showSuccessBanner) {
      const timer = setTimeout(() => {
        setShowSuccessBanner(false)
      }, 5000)

      return () => clearTimeout(timer)
    }
  }, [showSuccessBanner])

  const handleSuccess = (email: string) => {
    setShowSuccessBanner(true)
    onSuccess?.(email)
  }

  const handleCloseBanner = () => {
    setShowSuccessBanner(false)
  }

  return (
    <div className="h-full p-8 flex flex-col justify-between">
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

      {/* LOGO MELCE */}
      <div className="absolute top-10 left-10">
        <img
          src="/MELCE_LOGO.png"
          alt="MELCE"
          className="h-[48px] w-auto"
        />
      </div>
      
      <div className="w-full min-w-[550px] max-w-2xl h-auto min-h-[500px] mx-auto items-center justify-center rounded-3xl bg-white overflow-hidden shadow-sm">
        <div className="p-8">
          <ForgotPasswordForm onBackToLogin={onBackToLogin} onSuccess={handleSuccess} />
        </div>
      </div>
    </div>
  )
}


