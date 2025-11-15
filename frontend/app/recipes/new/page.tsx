import { RecipeForm } from '@/components/RecipeForm';

export default function NewRecipePage() {
  return (
    <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">Create New Recipe</h1>
        <p className="text-gray-600">Share your culinary creation with the world</p>
      </div>

      <RecipeForm />
    </main>
  );
}
