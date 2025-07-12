'use client';

import React, { useState } from 'react';
import {
    Container,
    Typography,
    Box,
    AppBar,
    Toolbar,
} from '@mui/material';
import FilterBar from '@/components/FilterBar';
import InboxTable from '@/components/InboxTable';

export default function Home() {
    const [selectedCategory, setSelectedCategory] = useState<string>('');
    const [selectedEntities, setSelectedEntities] = useState<string[]>([]);

    return (
        <Box sx={{ flexGrow: 1 }}>
            <AppBar position="static" color="primary">
                <Toolbar>
                    <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                        Inbox AI
                    </Typography>
                </Toolbar>
            </AppBar>

            <Container maxWidth="xl" sx={{ mt: 3 }}>
                <FilterBar
                    selectedCategory={selectedCategory}
                    selectedEntities={selectedEntities}
                    onCategoryChange={setSelectedCategory}
                    onEntitiesChange={setSelectedEntities}
                />

                <InboxTable
                    selectedCategory={selectedCategory}
                    selectedEntities={selectedEntities}
                />
            </Container>
        </Box>
    );
}
