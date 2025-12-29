# Flux Frontend

Modern React dashboard for cost optimization insights.

## Features

- Real-time analysis display
- Cost metrics visualization
- Findings table with confidence scores
- Responsive design
- Toast notifications

## Installation

```bash
yarn install
```

## Running

```bash
yarn start
```

Visit: http://localhost:3000

## Tech Stack

- React 19
- Tailwind CSS
- Shadcn UI components
- Lucide icons
- Recharts (for future visualizations)
- Axios for API calls

## Configuration

Set backend URL in `.env`:

```
REACT_APP_BACKEND_URL=http://localhost:8001
```

## Structure

```
src/
├── App.js
├── components/
│   ├── Dashboard.js      # Main dashboard
│   ├── FindingsTable.js  # Findings display
│   └── ui/               # Shadcn components
└── App.css
```
