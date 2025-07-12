'use client';

import React, { useState, useEffect } from 'react';
import {
    Table,
    TableBody,
    TableCell,
    TableContainer,
    TableHead,
    TableRow,
    Paper,
    IconButton,
    Chip,
    Typography,
    Box,
    CircularProgress,
    Alert,
} from '@mui/material';
import { ArrowUpward, ArrowDownward } from '@mui/icons-material';
import { fetchMessages, Message, SortColumn, SortOrder } from '@/api/api';

interface InboxTableProps {
    selectedCategory: string;
    selectedEntities: string[];
}

export default function InboxTable({ selectedCategory, selectedEntities }: InboxTableProps) {
    const [messages, setMessages] = useState<Message[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [sortBy, setSortBy] = useState<SortColumn>('created_at');
    const [sortOrder, setSortOrder] = useState<SortOrder>('desc');

    const loadMessages = async () => {
        try {
            setLoading(true);
            setError(null);
            const response = await fetchMessages(
                selectedCategory || undefined,
                selectedEntities.length > 0 ? selectedEntities : undefined,
                sortBy,
                sortOrder
            );
            setMessages(response.messages);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load messages');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadMessages();
    }, [selectedCategory, selectedEntities, sortBy, sortOrder]);

    const handleSort = (column: SortColumn) => {
        if (sortBy === column) {
            setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
        } else {
            setSortBy(column);
            setSortOrder('desc');
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleString();
    };

    const getSortIcon = (column: SortColumn) => {
        if (sortBy !== column) return null;
        return sortOrder === 'asc' ? <ArrowUpward /> : <ArrowDownward />;
    };

    const columns: { key: SortColumn; label: string; width?: string }[] = [
        { key: 'id', label: 'ID', width: '80px' },
        { key: 'source', label: 'Source', width: '120px' },
        { key: 'category', label: 'Category', width: '120px' },
        { key: 'created_at', label: 'Created', width: '180px' },
        { key: 'updated_at', label: 'Updated', width: '180px' },
    ];

    if (loading) {
        return (
            <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                <CircularProgress />
            </Box>
        );
    }

    if (error) {
        return (
            <Alert severity="error" sx={{ mb: 2 }}>
                {error}
            </Alert>
        );
    }

    return (
        <TableContainer component={Paper}>
            <Table>
                <TableHead>
                    <TableRow>
                        {columns.map((column) => (
                            <TableCell
                                key={column.key}
                                sx={{
                                    fontWeight: 'bold',
                                    cursor: 'pointer',
                                    userSelect: 'none',
                                    width: column.width,
                                    '&:hover': { backgroundColor: 'action.hover' }
                                }}
                                onClick={() => handleSort(column.key)}
                            >
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    {column.label}
                                    <IconButton size="small" sx={{ p: 0 }}>
                                        {getSortIcon(column.key)}
                                    </IconButton>
                                </Box>
                            </TableCell>
                        ))}
                        <TableCell sx={{ fontWeight: 'bold' }}>Content</TableCell>
                        <TableCell sx={{ fontWeight: 'bold', width: '200px' }}>Entities</TableCell>
                    </TableRow>
                </TableHead>
                <TableBody>
                    {messages.length === 0 ? (
                        <TableRow>
                            <TableCell colSpan={7} sx={{ textAlign: 'center', py: 4 }}>
                                <Typography variant="body2" color="text.secondary">
                                    No messages found
                                </Typography>
                            </TableCell>
                        </TableRow>
                    ) : (
                        messages.map((message) => (
                            <TableRow key={message.id} hover>
                                <TableCell>{message.id}</TableCell>
                                <TableCell>{message.source}</TableCell>
                                <TableCell>
                                    <Chip label={message.category} size="small" color="primary" />
                                </TableCell>
                                <TableCell sx={{ fontSize: '0.875rem' }}>
                                    {formatDate(message.created_at)}
                                </TableCell>
                                <TableCell sx={{ fontSize: '0.875rem' }}>
                                    {formatDate(message.updated_at)}
                                </TableCell>
                                <TableCell sx={{ maxWidth: '300px' }}>
                                    <Typography
                                        variant="body2"
                                        sx={{
                                            overflow: 'hidden',
                                            textOverflow: 'ellipsis',
                                            display: '-webkit-box',
                                            WebkitLineClamp: 2,
                                            WebkitBoxOrient: 'vertical',
                                        }}
                                    >
                                        {message.content}
                                    </Typography>
                                </TableCell>
                                <TableCell>
                                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                                        {message.entities.map((entity) => (
                                            <Chip
                                                key={entity}
                                                label={entity}
                                                size="small"
                                                variant="outlined"
                                                color="secondary"
                                            />
                                        ))}
                                    </Box>
                                </TableCell>
                            </TableRow>
                        ))
                    )}
                </TableBody>
            </Table>
        </TableContainer>
    );
}
