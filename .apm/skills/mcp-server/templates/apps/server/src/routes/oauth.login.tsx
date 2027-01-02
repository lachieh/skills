import { useForm } from '@tanstack/react-form';
import { useMutation } from '@tanstack/react-query';
import { createFileRoute } from '@tanstack/react-router';

import { continueAuthorization, credentials } from '../features/oauth/authorization';

export const Route = createFileRoute('/oauth/login')({ ssr: false, component: Login });

function Login() {
  const login = useMutation({
    mutationFn: continueAuthorization,
    retry: false,
    gcTime: 0,
    networkMode: 'always',
  });
  const form = useForm({
    defaultValues: { email: '', password: '' },
    validators: { onSubmit: credentials },
    onSubmit: async ({ value }) => {
      try {
        await login.mutateAsync(value);
      } catch {
        form.setErrorMap({
          onSubmit: { form: 'Sign-in failed. Check your details or try again later.', fields: {} },
        });
      } finally {
        login.reset();
      }
    },
  });
  return (
    <main>
      <h1>Sign in to connect</h1>
      <form
        noValidate
        onSubmit={(event) => {
          event.preventDefault();
          void form.handleSubmit();
        }}
      >
        {(['email', 'password'] as const).map((name) => (
          <form.Field key={name} name={name}>
            {(field) => (
              <label>
                {name === 'email' ? 'Email' : 'Password'}
                <input
                  type={name}
                  autoComplete={name === 'email' ? 'username' : 'current-password'}
                  value={field.state.value}
                  onBlur={field.handleBlur}
                  onChange={(event) => field.handleChange(event.target.value)}
                />
                {field.state.meta.errors.map((error) => error?.message).join(' ')}
              </label>
            )}
          </form.Field>
        ))}
        <form.Subscribe selector={(state) => state.errors}>
          {(errors) => (
            <p role="alert">{errors.filter((error) => typeof error === 'string').join(' ')}</p>
          )}
        </form.Subscribe>
        <button disabled={login.isPending}>Sign in</button>
      </form>
    </main>
  );
}
