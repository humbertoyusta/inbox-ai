'use client';

import React, { useState, useEffect } from 'react';
import {
    Box,
    FormControl,
    InputLabel,
    Select,
    MenuItem,
    TextField,
    Chip,
    Typography,
    SelectChangeEvent,
    Alert,
} from '@mui/material';
import { fetchCategories } from '@/api/api';

interface FilterBarProps {
    selectedCategory: string;
    selectedEntities: string[];
    onCategoryChange: (category: string) => void;
    onEntitiesChange: (entities: string[]) => void;
}

export default function FilterBar({
    selectedCategory,
    selectedEntities,
    onCategoryChange,
    onEntitiesChange,
}: FilterBarProps) {
    const [categories, setCategories] = useState<string[]>([]);
    const [entityInput, setEntityInput] = useState('');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const loadCategories = async () => {
            try {
                setError(null);
                const response = await fetchCategories();
                setCategories(response.categories);
            } catch (error) {
                console.error('Failed to load categories:', error);
                setError('Failed to load categories. Please check if the API server is running.');
            } finally {
                setLoading(false);
            }
        };

        loadCategories();
    }, []);

    const handleCategoryChange = (event: SelectChangeEvent) => {
        onCategoryChange(event.target.value);
    };

    const handleEntityInputKeyPress = (event: React.KeyboardEvent) => {
        if (event.key === 'Enter' && entityInput.trim()) {
            const newEntity = entityInput.trim();
            if (!selectedEntities.includes(newEntity)) {
                onEntitiesChange([...selectedEntities, newEntity]);
            }
            setEntityInput('');
        }
    };

    const handleEntityDelete = (entityToDelete: string) => {
        onEntitiesChange(selectedEntities.filter(entity => entity !== entityToDelete));
    };

    return (
        <Box>
            {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                    {error}
                </Alert>
            )}
            <Box sx={{
                display: 'flex',
                gap: 2,
                alignItems: 'start',
                flexWrap: 'wrap',
                padding: 2,
                backgroundColor: 'background.paper',
                borderRadius: 1,
                marginBottom: 2
            }}>
                <FormControl variant="outlined" size="small" sx={{ minWidth: 200 }}>
                    <InputLabel>Category</InputLabel>
                    <Select
                        value={selectedCategory}
                        onChange={handleCategoryChange}
                        label="Category"
                        disabled={loading}
                    >
                        <MenuItem value="">
                            <em>All Categories</em>
                        </MenuItem>
                        {categories.map((category) => (
                            <MenuItem key={category} value={category}>
                                {category}
                            </MenuItem>
                        ))}
                    </Select>
                </FormControl>

                <Box sx={{ flex: 1, minWidth: 300 }}>
                    <TextField
                        label="Add Entity Filter"
                        variant="outlined"
                        size="small"
                        value={entityInput}
                        onChange={(e) => setEntityInput(e.target.value)}
                        onKeyUp={handleEntityInputKeyPress}
                        placeholder="Type entity and press Enter"
                        fullWidth
                    />
                    <Box sx={{ mt: 1, display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                        {selectedEntities.map((entity) => (
                            <Chip
                                key={entity}
                                label={entity}
                                onDelete={() => handleEntityDelete(entity)}
                                color="primary"
                                variant="outlined"
                                size="small"
                            />
                        ))}
                    </Box>
                </Box>
            </Box>
        </Box>
    );
}
