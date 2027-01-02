import { useForm } from '@tanstack/react-form';
import { useMutation } from '@tanstack/react-query';
import { createFileRoute } from '@tanstack/react-router';

import { continueAuthorization, decision } from '../features/oauth/authorization';

export const Route = createFileRoute('/oauth/consent')({ ssr: false, component: Consent });

function Consent() {
  const params = new URLSearchParams(window.location.search);
  const consent = useMutation({ mutationFn: continueAuthorization, retry: false });
  const form = useForm({
    defaultValues: { accept: false },
    validators: { onSubmit: decision },
    onSubmit: async ({ value }) => {
      try {
        await consent.mutateAsync(value);
      } catch {
        form.setErrorMap({
          onSubmit: { form: 'Unable to continue. Reconnect from your client.', fields: {} },
        });
      }
    },
  });
  function decide(accept: boolean) {
    form.setFieldValue('accept', accept);
    void form.handleSubmit();
  }
  return (
    <main>
      <h1>Allow access?</h1>
      <p>
        Client <bdi>{params.get('client_id')}</bdi>
      </p>
      <p>
        Return address <bdi>{params.get('redirect_uri')}</bdi>
      </p>
      <p>Resource {params.getAll('resource').join(', ')}</p>
      <p>Permissions {params.get('scope')}</p>
      <form.Subscribe selector={(state) => state.errors}>
        {(errors) => (
          <p role="alert">{errors.filter((error) => typeof error === 'string').join(' ')}</p>
        )}
      </form.Subscribe>
      <button disabled={consent.isPending} onClick={() => decide(false)}>
        Deny
      </button>
      <button disabled={consent.isPending} onClick={() => decide(true)}>
        Allow
      </button>
    </main>
  );
}
