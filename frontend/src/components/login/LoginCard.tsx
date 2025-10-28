import { LoginForm } from './LoginForm'

type LoginCardProps = {
  onForgotPassword?: () => void
  onSubmit?: (data: { email: string; password: string; remember: boolean }) => void
}

export function LoginCard({ onForgotPassword, onSubmit }: LoginCardProps) {
  return (
    <div className="rounded-3xl bg-white h-[85vh] md:h-[95vh] w-[80vh] md:w-[76vh] max-w-[700px] md:max-w-[732px] overflow-hidden">
      <div className="h-full bg-gradient-to-b from-[rgba(206,222,226,1)] to-[rgba(248,244,238,1)] p-8 flex flex-col justify-between">
        {/* LOGO AJUSTADO */}
        <div className="mt-24 pl-16 pr-16 text-left">
          <img
            src="/MELCE_LOGO.png"
            alt="MELCE"
            className="h-[64px] w-auto" // altura reduzida e largura automática
          />
        </div>

        <div className="mt-8 pl-16 pr-16 text-left">
          <h2 className="text-4xl font-medium text-slate-800">Bem-vindo de volta!</h2>
          <p className="text-xl mt-2 text-slate-600">Faça login para acesse sua conta!</p>
        </div>

        <LoginForm onForgotPassword={onForgotPassword} onSubmit={onSubmit} />

        <p className="text-center text-xl text-slate-400 mt-4">
          Copyright © 2025 MELCE. Todos os direitos reservados.
        </p>
      </div>
    </div>
  )
}
