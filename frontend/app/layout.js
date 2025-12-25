import './globals.css'

export const metadata = {
    title: 'AI Job Matcher - Find Your Perfect Opportunity',
    description: 'Upload your resume and discover highly relevant job opportunities matched to your experience and skills using AI.',
    keywords: 'job search, AI job matching, resume parser, career opportunities',
}

export default function RootLayout({ children }) {
    return (
        <html lang="en">
            <head>
                <meta name="viewport" content="width=device-width, initial-scale=1" />
                <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🎯</text></svg>" />
            </head>
            <body>{children}</body>
        </html>
    )
}
