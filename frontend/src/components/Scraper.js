import React, { useState } from 'react';
import axios from 'axios';
import '../styles/Scraper.css';
import loadingIcon from '../assets/loading.svg';

function Scraper({ user }) {
  const [siteName, setSiteName] = useState(''); // New state for site name
  const [emailDomain, setEmailDomain] = useState('');
  const [sector, setSector] = useState('');
  const [query, setQuery] = useState('');
  const [scraperLoading, setScraperLoading] = useState(false);
  const [processLoading, setProcessLoading] = useState(false);
  const [emailLoading, setEmailLoading] = useState(false);
  const [senderEmail, setSenderEmail] = useState('');
  const [senderPassword, setSenderPassword] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [companyAddress, setCompanyAddress] = useState('');
  const [unsubscribeLink, setUnsubscribeLink] = useState('');
  const [message, setMessage] = useState('');

  const username = user.email.split('@')[0];

  const handleQueryGenerate = () => {
    // Validate inputs
    if (!siteName || !emailDomain || !sector) {
      setMessage('Please enter site name, email domain, and sector');
      return;
    }

    // Concatenate siteName, emailDomain, and sector
    const generatedQuery = `site:${siteName} "${emailDomain}" "${sector}"`;
    setQuery(generatedQuery);
    setMessage('Query generated');
  };

  const handleScrape = async () => {
    if (!query) {
      setMessage('Generate a query first');
      return;
    }
    setScraperLoading(true);
    setMessage('');
    try {
      const response = await axios.post('http://localhost:5000/api/scrape', {
        query,
        num_results: 50,
        max_pages: 5,
      });
      setMessage(response.data.message || 'Scraping completed');
    } catch (err) {
      setMessage(
        err.response?.data?.error || 'Error during scraping. Check backend logs.'
      );
    } finally {
      setScraperLoading(false);
    }
  };

  const handleProcess = async () => {
    setProcessLoading(true);
    setMessage('');
    try {
      const response = await axios.post('http://localhost:5000/api/process');
      setMessage(response.data.message || 'Processing completed');
    } catch (err) {
      setMessage(
        err.response?.data?.error || 'Error during processing. Check backend logs.'
      );
    } finally {
      setProcessLoading(false);
    }
  };

  const handleDownload = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/download');
      const blob = new Blob([response.data.data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'scored_data.csv';
      a.click();
      window.URL.revokeObjectURL(url);
      setMessage('CSV downloaded');
    } catch (err) {
      setMessage('Error downloading CSV. Check backend logs.');
    }
  };

  const handleReset = async () => {
    try {
      await axios.post('http://localhost:5000/api/reset');
      setMessage('CSV files reset');
    } catch (err) {
      setMessage('Error resetting CSV. Check backend logs.');
    }
  };

  const handleEmail = async () => {
    if (!senderEmail || !senderPassword || !companyName) {
      setMessage('Please enter sender email, password, and company name');
      return;
    }
    setEmailLoading(true);
    setMessage('');
    try {
      const response = await axios.post('http://localhost:5000/api/email', {
        sender_email: senderEmail,
        sender_password: senderPassword,
        company_name: companyName,
        company_address: companyAddress,
        unsubscribe_link: unsubscribeLink,
      });
      setMessage(response.data.message || 'Emails sent');
    } catch (err) {
      setMessage(
        err.response?.data?.error || 'Error sending emails. Check email_log.txt.'
      );
    } finally {
      setEmailLoading(false);
    }
  };

  return (
    <div className="scraper-container">
      <h1>Welcome, {username}</h1>
      <h3>Start Scraping</h3>
      <div className="input-group">
        <input
          type="text"
          placeholder="Site Name (e.g., linkedin.com)"
          value={siteName}
          onChange={(e) => setSiteName(e.target.value)}
        />
        <input
          type="text"
          placeholder="Email Domain (e.g., gmail.com)"
          value={emailDomain}
          onChange={(e) => setEmailDomain(e.target.value)}
        />
        <input
          type="text"
          placeholder="Sector (e.g., manager)"
          value={sector}
          onChange={(e) => setSector(e.target.value)}
        />
        <button onClick={handleQueryGenerate}>Generate Query</button>
      </div>
      <div className="query-display">
        <input type="text" value={query} readOnly />
        <button onClick={handleScrape} disabled={scraperLoading}>
          {scraperLoading ? (
            <img src={loadingIcon} alt="Loading" className="loading-icon" />
          ) : (
            'Scrape'
          )}
        </button>
      </div>
      <button onClick={handleProcess} disabled={processLoading}>
        {processLoading ? (
          <img src={loadingIcon} alt="Loading" className="loading-icon" />
        ) : (
          'Process Data'
        )}
      </button>
      <div className="action-buttons">
        <button onClick={handleDownload}>Download CSV</button>
        <button onClick={handleReset}>Reset CSV</button>
      </div>
      <h3>Start Emailing</h3>
      <div className="input-group">
        <input
          type="email"
          placeholder="Sender Email (e.g., your.email@gmail.com)"
          value={senderEmail}
          onChange={(e) => setSenderEmail(e.target.value)}
        />
        <input
          type="password"
          placeholder="Sender App Password"
          value={senderPassword}
          onChange={(e) => setSenderPassword(e.target.value)}
        />
        <input
          type="text"
          placeholder="Company Name"
          value={companyName}
          onChange={(e) => setCompanyName(e.target.value)}
        />
        <input
          type="text"
          placeholder="Company Address"
          value={companyAddress}
          onChange={(e) => setCompanyAddress(e.target.value)}
        />
        <input
          type="text"
          placeholder="Unsubscribe Link (e.g., https://example.com/unsubscribe)"
          value={unsubscribeLink}
          onChange={(e) => setUnsubscribeLink(e.target.value)}
        />
      </div>
      <button onClick={handleEmail} disabled={emailLoading}>
        {emailLoading ? (
          <img src={loadingIcon} alt="Loading" className="loading-icon" />
        ) : (
          'Send Emails'
        )}
      </button>
      {message && <p className="message">{message}</p>}
    </div>
  );
}

export default Scraper;