import React, { useState, useEffect } from 'react';
import { X, Plus, Trash2, Image, Layers, DollarSign, Package } from 'lucide-react';
import { productService } from '../../services/productService';

export default function ProductModal({ isOpen, onClose, onSaved, productToEdit }) {
  const [categories, setCategories] = useState([]);
  const [formData, setFormData] = useState({
    title: '',
    brand: '',
    category_id: '',
    price: '',
    discount_percent: 0,
    stock: 1,
    description: '',
    images: [''],
    specifications: [{ key: '', value: '' }],
    is_active: true,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    // Load categories dynamically
    const fetchCats = async () => {
      try {
        const cats = await productService.getCategories();
        setCategories(cats || []);
        if (cats && cats.length > 0 && !formData.category_id && !productToEdit) {
          setFormData((prev) => ({ ...prev, category_id: cats[0].slug || cats[0].id }));
        }
      } catch (err) {
        console.error('Failed to load categories', err);
      }
    };
    if (isOpen) {
      fetchCats();
    }
  }, [isOpen]);

  useEffect(() => {
    if (productToEdit) {
      // Map specifications dict to array of {key, value}
      const specArray = productToEdit.specifications
        ? Object.entries(productToEdit.specifications).map(([key, value]) => ({
            key,
            value: String(value),
          }))
        : [{ key: '', value: '' }];

      setFormData({
        title: productToEdit.title || '',
        brand: productToEdit.brand || '',
        category_id: productToEdit.category_id || '',
        price: productToEdit.price || '',
        discount_percent: productToEdit.discount_percent || 0,
        stock: productToEdit.stock ?? 1,
        description: productToEdit.description || '',
        images: productToEdit.images && productToEdit.images.length > 0 ? productToEdit.images : [''],
        specifications: specArray.length > 0 ? specArray : [{ key: '', value: '' }],
        is_active: productToEdit.is_active ?? true,
      });
    } else {
      setFormData({
        title: '',
        brand: '',
        category_id: categories.length > 0 ? categories[0].slug || categories[0].id : '',
        price: '',
        discount_percent: 0,
        stock: 1,
        description: '',
        images: [''],
        specifications: [{ key: '', value: '' }],
        is_active: true,
      });
    }
    setError('');
  }, [productToEdit, isOpen]);

  if (!isOpen) return null;

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  // Image array handlers
  const handleImageChange = (index, val) => {
    const newImgs = [...formData.images];
    newImgs[index] = val;
    setFormData((prev) => ({ ...prev, images: newImgs }));
  };

  const addImageField = () => {
    setFormData((prev) => ({ ...prev, images: [...prev.images, ''] }));
  };

  const removeImageField = (index) => {
    if (formData.images.length <= 1) return;
    setFormData((prev) => ({
      ...prev,
      images: prev.images.filter((_, i) => i !== index),
    }));
  };

  // Specifications key-value handlers
  const handleSpecChange = (index, field, val) => {
    const newSpecs = [...formData.specifications];
    newSpecs[index][field] = val;
    setFormData((prev) => ({ ...prev, specifications: newSpecs }));
  };

  const addSpecRow = () => {
    setFormData((prev) => ({
      ...prev,
      specifications: [...prev.specifications, { key: '', value: '' }],
    }));
  };

  const removeSpecRow = (index) => {
    setFormData((prev) => ({
      ...prev,
      specifications: prev.specifications.filter((_, i) => i !== index),
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    // Validations
    if (!formData.title.trim() || formData.title.length < 3) {
      setError('Title must be at least 3 characters long.');
      return;
    }
    if (!formData.brand.trim()) {
      setError('Brand is required.');
      return;
    }
    if (!formData.description.trim() || formData.description.length < 10) {
      setError('Description must be at least 10 characters.');
      return;
    }
    if (Number(formData.price) <= 0) {
      setError('Price must be greater than 0.');
      return;
    }
    if (Number(formData.stock) < 0) {
      setError('Stock cannot be negative.');
      return;
    }

    // Filter valid image URLs
    const validImages = formData.images
      .map((url) => url.trim())
      .filter((url) => url.length > 0);

    if (validImages.length === 0) {
      setError('Please provide at least one product image URL.');
      return;
    }

    // Convert specs array back to dictionary
    const specsDict = {};
    formData.specifications.forEach((s) => {
      if (s.key.trim() && s.value.trim()) {
        specsDict[s.key.trim()] = s.value.trim();
      }
    });

    const payload = {
      title: formData.title.trim(),
      brand: formData.brand.trim(),
      category_id: formData.category_id || (categories[0]?.slug || 'laptops'),
      price: parseFloat(formData.price),
      discount_percent: parseFloat(formData.discount_percent || 0),
      stock: parseInt(formData.stock, 10),
      description: formData.description.trim(),
      images: validImages,
      specifications: specsDict,
      is_active: formData.is_active,
    };

    setLoading(true);
    try {
      if (productToEdit) {
        await productService.updateProduct(productToEdit.id, payload);
      } else {
        await productService.createProduct(payload);
      }
      onSaved();
      onClose();
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Failed to save product.';
      setError(typeof msg === 'string' ? msg : JSON.stringify(msg));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-3xl w-full max-h-[90vh] flex flex-col overflow-hidden animate-fadeIn">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 bg-gray-50/50">
          <div className="flex items-center gap-2">
            <Package className="w-5 h-5 text-indigo-600" />
            <h2 className="text-xl font-bold text-gray-900">
              {productToEdit ? 'Edit Product' : 'Add New Electronics Product'}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto p-6 space-y-6">
          {error && (
            <div className="p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded-xl">
              {error}
            </div>
          )}

          {/* Basic Info */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="md:col-span-2">
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Product Title *
              </label>
              <input
                type="text"
                name="title"
                value={formData.title}
                onChange={handleChange}
                placeholder="e.g. Sony WH-1000XM5 Wireless Headphones"
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Brand *
              </label>
              <input
                type="text"
                name="brand"
                value={formData.brand}
                onChange={handleChange}
                placeholder="e.g. Sony, Apple, Samsung, Dell"
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Category *
              </label>
              <select
                name="category_id"
                value={formData.category_id}
                onChange={handleChange}
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none bg-white"
                required
              >
                {categories.map((c) => (
                  <option key={c.id || c.slug} value={c.slug || c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Pricing & Inventory */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 bg-gray-50/70 p-4 rounded-xl border border-gray-200">
            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Base Price (₹) *
              </label>
              <input
                type="number"
                name="price"
                value={formData.price}
                onChange={handleChange}
                min="1"
                step="0.01"
                placeholder="24999.00"
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none bg-white"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Discount (%)
              </label>
              <input
                type="number"
                name="discount_percent"
                value={formData.discount_percent}
                onChange={handleChange}
                min="0"
                max="90"
                step="0.1"
                placeholder="0"
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none bg-white"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
                Stock Quantity *
              </label>
              <input
                type="number"
                name="stock"
                value={formData.stock}
                onChange={handleChange}
                min="0"
                placeholder="10"
                className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none bg-white"
                required
              />
            </div>
          </div>

          {/* Description */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">
              Description *
            </label>
            <textarea
              name="description"
              rows="3"
              value={formData.description}
              onChange={handleChange}
              placeholder="Provide a detailed overview of the product specifications, features, warranty, and package contents..."
              className="w-full px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-indigo-500 text-sm outline-none"
              required
            ></textarea>
          </div>

          {/* Image URLs */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600">
                Image URLs * (Direct HTTP/HTTPS links)
              </label>
              <button
                type="button"
                onClick={addImageField}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1"
              >
                <Plus className="w-3.5 h-3.5" /> Add Image URL
              </button>
            </div>
            <div className="space-y-2">
              {formData.images.map((img, idx) => (
                <div key={idx} className="flex items-center gap-2">
                  <input
                    type="url"
                    value={img}
                    onChange={(e) => handleImageChange(idx, e.target.value)}
                    placeholder="https://images.unsplash.com/..."
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                  />
                  {formData.images.length > 1 && (
                    <button
                      type="button"
                      onClick={() => removeImageField(idx)}
                      className="p-2 text-red-500 hover:text-red-700 hover:bg-red-50 rounded-lg"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Dynamic Technical Specifications */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="block text-xs font-semibold uppercase tracking-wider text-gray-600">
                Technical Specifications (Key - Value Pairs)
              </label>
              <button
                type="button"
                onClick={addSpecRow}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 flex items-center gap-1"
              >
                <Plus className="w-3.5 h-3.5" /> Add Spec Row
              </button>
            </div>
            <div className="space-y-2">
              {formData.specifications.map((spec, idx) => (
                <div key={idx} className="flex items-center gap-2">
                  <input
                    type="text"
                    placeholder="Spec Name (e.g. RAM)"
                    value={spec.key}
                    onChange={(e) => handleSpecChange(idx, 'key', e.target.value)}
                    className="w-1/3 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                  />
                  <input
                    type="text"
                    placeholder="Value (e.g. 16GB DDR5)"
                    value={spec.value}
                    onChange={(e) => handleSpecChange(idx, 'value', e.target.value)}
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                  />
                  <button
                    type="button"
                    onClick={() => removeSpecRow(idx)}
                    className="p-2 text-gray-400 hover:text-red-500 hover:bg-gray-100 rounded-lg"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Active Status */}
          <div className="flex items-center gap-3 pt-2">
            <input
              type="checkbox"
              id="is_active"
              name="is_active"
              checked={formData.is_active}
              onChange={handleChange}
              className="w-4 h-4 text-indigo-600 rounded focus:ring-indigo-500 border-gray-300"
            />
            <label htmlFor="is_active" className="text-sm font-medium text-gray-700">
              Publish & List in Nexora Catalog (Active)
            </label>
          </div>

          {/* Modal Actions */}
          <div className="flex items-center justify-end gap-3 pt-4 border-t border-gray-100">
            <button
              type="button"
              onClick={onClose}
              disabled={loading}
              className="px-5 py-2.5 border border-gray-300 text-gray-700 rounded-xl hover:bg-gray-50 text-sm font-medium transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold shadow-md shadow-indigo-200 transition-colors flex items-center gap-2"
            >
              {loading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                  Saving...
                </>
              ) : productToEdit ? (
                'Save Changes'
              ) : (
                'Create Product'
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
