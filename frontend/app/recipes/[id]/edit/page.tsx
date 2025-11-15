'use client';

import { useEffect, useState } from 'react';
import { useParams } from 'next/navigation';
import { Recipe } from '@/lib/types';
import { api } from '@/lib/api';
import { RecipeForm } from '@/components/RecipeForm';
import { Loading } from '@/components/Loading';
import { ErrorMessage } from '@/components/ErrorMessage';

export default function EditRecipePage() {
  const params = useParams();
  const id = parseInt(params.id as string);

  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchRecipe = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getRecipe(id);
      setRecipe(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load recipe');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id) {
      fetchRecipe();
    }
  }, [id]);

  if (loading) {
    return (
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Loading message="Loading recipe..." />
      </main>
    );
  }

  if (error || !recipe) {
    return (
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <ErrorMessage message={error || 'Recipe not found'} onRetry={fetchRecipe} />
      </main>
    );
  }

  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">Edit Recipe</h1>
        <p className="text-gray-600">Update your recipe details</p>
      </div>

      <RecipeForm recipe={recipe} isEdit />
    </main>
  );
}
