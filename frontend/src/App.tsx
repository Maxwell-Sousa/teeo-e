import { useState, useEffect, lazy, Suspense } from 'react'
import { FirstAccessCard } from './components/first-access'
import { SideImage } from './components/login/SideImage'
import { ForgotPasswordCard, EmailVerificationCard, PasswordResetCard } from './components/forgot-password'
import { api } from './config/api'

const LoginCard = lazy(() =>
  import('./components/login/LoginCard').then((m) => ({ default: m.LoginCard }))
)

type AppView = 'login' | 'first-access' | 'forgot-password' | 'email-verification' | 'password-reset' | 'dashboard'

function App() {
  // Estado para controlar qual tela mostrar
  // Em uma aplicação real, isso seria controlado por roteamento ou contexto de autenticação
  const [currentView, setCurrentView] = useState<AppView>('login')
  const [userEmail, setUserEmail] = useState<string>('')
  const [isInitialized, setIsInitialized] = useState(false)
  const [firstAccessStep, setFirstAccessStep] = useState<'password' | 'success'>('password')

  // Verificar apenas uma vez ao montar o componente
  useEffect(() => {
    if (isInitialized) return;
    
    const token = api.getToken();
    if (token) {
      const firstAccess = api.getFirstAccess();
      if (firstAccess) {
        setCurrentView('first-access');
      } else {
        // Se não é primeiro acesso, redirecionar para dashboard
        setCurrentView('dashboard');
      }
    }
    setIsInitialized(true);
  }, [isInitialized]);

  // Reset firstAccessStep quando mudar de view
  useEffect(() => {
    if (currentView !== 'first-access') {
      setFirstAccessStep('password')
    }
  }, [currentView])

  const handleFirstAccessComplete = () => {
    // Após definir a senha, limpar tudo e redirecionar para login
    api.clearToken();
    // Redirecionar para login para que o usuário faça login novamente
    setCurrentView('login')
  }

  const handleLoginSuccess = () => {
    // Verificar se é primeiro acesso
    const firstAccess = api.getFirstAccess();
    if (firstAccess) {
      setCurrentView('first-access');
    } else {
      // Se não é primeiro acesso, ir para dashboard
      setCurrentView('dashboard');
    }
  }

  const handleLogout = () => {
    api.clearToken();
    setCurrentView('login');
  }

  const handleForgotPasswordSuccess = (email: string) => {
    // Após enviar código de recuperação, ir para verificação de email
    setUserEmail(email)
    setCurrentView('email-verification')
  }

  const handleEmailVerificationSuccess = () => {
    // Após verificar código, ir para redefinição de senha
    setCurrentView('password-reset')
  }

  const handlePasswordResetSuccess = () => {
    // Após redefinir senha, voltar para login
    setCurrentView('login')
  }

  // Login View Container
  if (currentView === 'login') {
    return (
      <div className="fixed inset-0 w-full overflow-hidden bg-white flex items-center justify-start pl-8 md:pl-56 pr-2 md:pr-10">
        <div className="w-full max-w-7xl">
          <div className="grid grid-cols-1 gap-32 md:gap-[25rem] md:grid-cols-2 justify-items-center">
            <Suspense fallback={null}>
              <>
                <LoginCard 
                  onForgotPassword={() => setCurrentView('forgot-password')}
                  onSubmit={handleLoginSuccess}
                />
                <SideImage src={'/Mask%20group.png'} alt="Imagem de destaque" />
              </>
            </Suspense>
          </div>
        </div>
      </div>
    )
  }

  // First Access View Container
  if (currentView === 'first-access') {
    return (
      <div className={`fixed inset-0 w-full overflow-hidden bg-complex-gradient ${firstAccessStep === 'success' ? 'flex items-center justify-center' : 'flex items-center justify-start pl-2 md:pl-6 pr-2 md:pr-4 xl:pr-6'}`}>
        {firstAccessStep === 'success' ? (
          <FirstAccessCard onComplete={handleFirstAccessComplete} currentStep={firstAccessStep} onStepChange={setFirstAccessStep} />
        ) : (
          <div className="w-full max-w-7xl">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-20 justify-items-center">
              <SideImage
                src={'/first-acess.png'}
                alt="Imagem de destaque"
                showOverlay={false}
                wrapperClassName="pl-8 md:pl-16 lg:pl-24 xl:pl-[30rem] items-center"
                imgClassName="h-[90vh] md:h-[104vh] max-w-[120px] md:max-w-[1300px]"
              />
              <FirstAccessCard onComplete={handleFirstAccessComplete} currentStep={firstAccessStep} onStepChange={setFirstAccessStep} />
            </div>
          </div>
        )}
      </div>
    )
  }

  // Dashboard View (placeholder - replace with your actual dashboard)
  if (currentView === 'dashboard') {
    return (
      <div className="fixed inset-0 w-full overflow-hidden bg-white flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-3xl font-bold mb-4">Dashboard</h1>
          <p className="mb-4">Você está logado com sucesso!</p>
          <button
            onClick={handleLogout}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Sair
          </button>
        </div>
      </div>
    )
  }

  // Email Verification View Container
  if (currentView === 'email-verification') {
    return (
      <EmailVerificationCard
        onBackToLogin={() => setCurrentView('login')}
        onSuccess={handleEmailVerificationSuccess}
        email={userEmail}
      />
    )
  }

  // Password Reset View Container
  if (currentView === 'password-reset') {
    return (
      <PasswordResetCard
        onBackToLogin={() => setCurrentView('login')}
        onSuccess={handlePasswordResetSuccess}
      />
    )
  }

  // Forgot Password View Container
  return (
    <div className="fixed inset-0 w-full overflow-hidden bg-complex-gradient flex items-center justify-center pl-2 md:pl-6 pr-2 md:pr-6">
      <div className="w-full max-w-7xl">
        <button
          onClick={() => setCurrentView('login')}
          className="fixed top-8 right-8 rounded-lg bg-[#343434] text-white px-10 py-2 text-md font-bold hover:opacity-90"
        >
          Voltar ao login
        </button>
        <ForgotPasswordCard 
          onBackToLogin={() => setCurrentView('login')}
          onSuccess={handleForgotPasswordSuccess}
        />
      </div>
    </div>
  )
}

export default App
