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
    const [selectedSource, setSelectedSource] = useState<string>('');
    const [selectedCategory, setSelectedCategory] = useState<string>('');
    const [selectedEntities, setSelectedEntities] = useState<string[]>([]);
    const [selectedDate, setSelectedDate] = useState<Date | null>(null);

    return (
        <Box sx={{ flexGrow: 1 }}>
            <AppBar position="static" color="primary">
                <Toolbar>
                    <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
                        Inbox AI
                    </Typography>
                </Toolbar>
            </AppBar>

            <Container maxWidth="xl" sx={{ mt: 3, mb: 4 }}>
                <FilterBar
                    selectedSource={selectedSource}
                    selectedCategory={selectedCategory}
                    selectedEntities={selectedEntities}
                    selectedDate={selectedDate}
                    onSourceChange={setSelectedSource}
                    onCategoryChange={setSelectedCategory}
                    onEntitiesChange={setSelectedEntities}
                    onDateChange={setSelectedDate}
                />

                <InboxTable
                    selectedSource={selectedSource}
                    selectedCategory={selectedCategory}
                    selectedEntities={selectedEntities}
                    selectedDate={selectedDate}
                />
            </Container>
        </Box>
    );
}
