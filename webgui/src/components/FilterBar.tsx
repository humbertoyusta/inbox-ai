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
    IconButton,
    Tooltip,
} from '@mui/material';
import { Clear } from '@mui/icons-material';
import { DateTimePicker } from '@mui/x-date-pickers/DateTimePicker';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import { AdapterDayjs } from '@mui/x-date-pickers/AdapterDayjs';
import dayjs, { Dayjs } from 'dayjs';
import { fetchCategories, fetchSources } from '@/api/api';

interface FilterBarProps {
    selectedSource: string;
    selectedCategory: string;
    selectedEntities: string[];
    selectedDate: Date | null;
    onSourceChange: (source: string) => void;
    onCategoryChange: (category: string) => void;
    onEntitiesChange: (entities: string[]) => void;
    onDateChange: (date: Date | null) => void;
}

export default function FilterBar({
    selectedSource,
    selectedCategory,
    selectedEntities,
    selectedDate,
    onSourceChange,
    onCategoryChange,
    onEntitiesChange,
    onDateChange,
}: FilterBarProps) {
    const [sources, setSources] = useState<string[]>([]);
    const [categories, setCategories] = useState<string[]>([]);
    const [entityInput, setEntityInput] = useState('');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const loadData = async () => {
            try {
                setError(null);
                const [sourcesResponse, categoriesResponse] = await Promise.all([
                    fetchSources(),
                    fetchCategories()
                ]);
                setSources(sourcesResponse.sources);
                setCategories(categoriesResponse.categories);
            } catch (error) {
                console.error('Failed to load filter data:', error);
                setError('Failed to load filter data. Please check if the API server is running.');
            } finally {
                setLoading(false);
            }
        };

        loadData();
    }, []);

    const handleSourceChange = (event: SelectChangeEvent) => {
        onSourceChange(event.target.value);
    };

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

    const handleDateChange = (newValue: Dayjs | null) => {
        onDateChange(newValue ? newValue.toDate() : null);
    };

    const handleClearDate = () => {
        onDateChange(null);
    };

    return (
        <LocalizationProvider dateAdapter={AdapterDayjs}>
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
                        <InputLabel>Source</InputLabel>
                        <Select
                            value={selectedSource}
                            onChange={handleSourceChange}
                            label="Source"
                            disabled={loading}
                        >
                            <MenuItem value="">
                                <em>All Sources</em>
                            </MenuItem>
                            {sources.map((source) => (
                                <MenuItem key={source} value={source}>
                                    {source}
                                </MenuItem>
                            ))}
                        </Select>
                    </FormControl>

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

                    <Box sx={{ minWidth: 280, display: 'flex', alignItems: 'center', gap: 1 }}>
                        <DateTimePicker
                            label="Filter messages sent after"
                            value={selectedDate ? dayjs(selectedDate) : null}
                            onChange={handleDateChange}
                            slotProps={{
                                textField: {
                                    size: 'small',
                                    variant: 'outlined',
                                    fullWidth: true,
                                },
                            }}
                        />
                        {selectedDate && (
                            <Tooltip title="Clear date filter">
                                <IconButton
                                    onClick={handleClearDate}
                                    size="small"
                                    sx={{ 
                                        color: 'text.secondary',
                                        '&:hover': { color: 'error.main' }
                                    }}
                                >
                                    <Clear />
                                </IconButton>
                            </Tooltip>
                        )}
                    </Box>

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
        </LocalizationProvider>
    );
}
