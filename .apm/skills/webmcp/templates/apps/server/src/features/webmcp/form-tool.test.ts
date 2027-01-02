// @vitest-environment jsdom
import { useField, useForm } from '@tanstack/react-form';
import { act, renderHook } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { z } from 'zod';

import { defineTool } from './tool';

it('submits through the mounted form and respects its business validation', async () => {
  const save = vi.fn();
  const { result, unmount } = renderHook(() => {
    const form = useForm({
      defaultValues: { date: '' },
      validators: {
        onSubmit: z.object({ date: z.iso.date().refine((date) => date !== '2030-01-01') }),
      },
      onSubmit: ({ value }) => save(value),
    });
    useField({ form, name: 'date' });
    return form;
  });
  const book = defineTool({
    name: 'book_date',
    description: 'Fill and submit the booking form.',
    input: z.object({ date: z.iso.date() }),
    async execute({ date }) {
      result.current.setFieldValue('date', date);
      await result.current.validateField('date', 'change');
      await result.current.handleSubmit();
    },
  });
  await act(async () => {
    await book.execute({ date: '2030-01-01' });
  });
  expect(save).not.toHaveBeenCalled();
  expect(result.current.state.isValid).toBe(false);
  await act(async () => {
    await book.execute({ date: '2030-01-02' });
  });
  expect(save).toHaveBeenCalledWith({ date: '2030-01-02' });
  unmount();
});
