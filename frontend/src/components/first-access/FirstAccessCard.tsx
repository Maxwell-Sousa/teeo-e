import { PasswordForm } from './PasswordForm'
import { SuccessState } from './SuccessState'
import { useState, useEffect } from 'react'
import { FiCheck, FiX } from 'react-icons/fi'

export type FirstAccessStep = 'password' | 'success'

type FirstAccessCardProps = {
  onComplete?: () => void
  currentStep?: FirstAccessStep
  onStepChange?: (step: FirstAccessStep) => void
}

export function FirstAccessCard({ onComplete, currentStep: externalStep, onStepChange }: FirstAccessCardProps) {
  const [currentStep, setCurrentStep] = useState<FirstAccessStep>(externalStep || 'password')
  const [showSuccessBanner, setShowSuccessBanner] = useState(true)

  useEffect(() => {
    // Banner desaparece automaticamente após 5 segundos
    const timer = setTimeout(() => {
      setShowSuccessBanner(false)
    }, 5000)

    return () => clearTimeout(timer)
  }, [])

  const handlePasswordSuccess = () => {
    setCurrentStep('success')
    onStepChange?.('success')
  }

  // Sincronizar com step externo
  useEffect(() => {
    if (externalStep) {
      setCurrentStep(externalStep)
    }
  }, [externalStep])

  const handleContinueToLogin = () => {
    onComplete?.()
  }

  const handleCloseBanner = () => {
    setShowSuccessBanner(false)
  }

  // Determina se deve centralizar (quando no success)
  const shouldCenter = currentStep === 'success'

  return (
    <>
      {/* Success Banner - Fixed to viewport - aparece apenas no password step */}
      {currentStep === 'password' && showSuccessBanner && (
        <div className="fixed top-4 right-4 z-50 animate-slide-down">
          <div className="rounded-lg shadow-lg px-6 py-4 min-w-[480px]" style={{ backgroundColor: '#00e78b' }}>
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3 flex-1">
                <div className="w-12 h-12 rounded-full bg-white flex items-center justify-center flex-shrink-0 mt-0.5">
                  <FiCheck size={20} className="text-green-500" />
                </div>
                <div className="flex-1">
                  <p className="font-bold text-lg text-white">E-mail validado!</p>
                  <p className="text-sm font-bold mt-1 text-white opacity-100">
                    Agora crie uma senha para acessar sua conta.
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

      <div className={`${shouldCenter ? 'w-full max-w-[600px]' : 'ml-[52rem] flex items-center justify-end w-full'}`}>
        <div
          className={`rounded-3xl bg-white h-auto overflow-hidden ${
            shouldCenter ? 'w-full' : 'w-[65vh] md:w-[90vh] max-w-[600px] md:max-w-[640px]'
          }`}
        >
        <div className="h-full p-8 py-16 flex flex-col justify-between">
          {/* LOGO MELCE - sempre visível */}
          <div className="absolute top-10 left-10">
            <img
              src="/MELCE_LOGO.png"
              alt="MELCE"
              className="h-[48px] w-auto"
            />
          </div>
          
          {currentStep === 'password' ? (
            <PasswordForm onSuccess={handlePasswordSuccess} />
          ) : (
            <SuccessState onContinue={handleContinueToLogin} />
          )}
        </div>
        </div>
      </div>
    </>
  )
}
