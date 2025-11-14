"""
News Sentiment Analysis for Trading Signals
Analyzes financial news, social media, and alternative data sources
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timedelta
import re
import requests
from bs4 import BeautifulSoup

# NLP libraries
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch

# Sentiment analysis
from textblob import TextBlob
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download NLTK data
try:
    nltk.data.find('vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon', quiet=True)


class FinancialSentimentAnalyzer:
    """
    Advanced sentiment analysis for financial news and social media
    Uses FinBERT (Financial BERT) for domain-specific analysis
    """
    
    def __init__(self, use_finbert: bool = True):
        """
        Initialize sentiment analyzer
        
        Args:
            use_finbert: Whether to use FinBERT (more accurate but slower)
        """
        self.use_finbert = use_finbert
        self.finbert_pipeline = None
        self.vader = SentimentIntensityAnalyzer()
        
        # Initialize FinBERT if requested
        if use_finbert:
            try:
                logger.info("Loading FinBERT model...")
                self.finbert_pipeline = pipeline(
                    "sentiment-analysis",
                    model="ProsusAI/finbert",
                    tokenizer="ProsusAI/finbert",
                    device=0 if torch.cuda.is_available() else -1
                )
                logger.info("FinBERT model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load FinBERT: {e}. Falling back to VADER.")
                self.use_finbert = False
                
        # Financial keywords for enhanced analysis
        self.positive_keywords = [
            'profit', 'growth', 'surge', 'rally', 'gain', 'rise', 'bullish',
            'breakthrough', 'acquisition', 'expansion', 'record', 'beat',
            'outperform', 'upgrade', 'strong', 'positive', 'success'
        ]
        
        self.negative_keywords = [
            'loss', 'decline', 'fall', 'crash', 'drop', 'bearish', 'weak',
            'concern', 'risk', 'sell-off', 'downgrade', 'miss', 'underperform',
            'warning', 'negative', 'failure', 'bankrupt', 'lawsuit'
        ]
        
    def analyze_text(self, text: str) -> Dict:
        """
        Analyze sentiment of a single text
        
        Args:
            text: Input text (news headline, article, tweet, etc.)
            
        Returns:
            Dictionary with sentiment scores and classification
        """
        if not text or len(text.strip()) == 0:
            return self._empty_sentiment()
        
        # Clean text
        text = self._clean_text(text)
        
        # FinBERT analysis (primary)
        finbert_score = 0.0
        if self.use_finbert and self.finbert_pipeline:
            try:
                result = self.finbert_pipeline(text[:512])[0]  # FinBERT max length
                label = result['label'].lower()
                confidence = result['score']
                
                if label == 'positive':
                    finbert_score = confidence
                elif label == 'negative':
                    finbert_score = -confidence
                else:  # neutral
                    finbert_score = 0.0
            except Exception as e:
                logger.warning(f"FinBERT analysis failed: {e}")
        
        # VADER analysis (backup/supplementary)
        vader_scores = self.vader.polarity_scores(text)
        vader_compound = vader_scores['compound']
        
        # TextBlob analysis (additional perspective)
        try:
            textblob_score = TextBlob(text).sentiment.polarity
        except:
            textblob_score = 0.0
        
        # Keyword-based scoring
        keyword_score = self._keyword_sentiment(text)
        
        # Combine scores with weights
        if self.use_finbert and self.finbert_pipeline:
            # FinBERT gets highest weight
            combined_score = (
                0.5 * finbert_score +
                0.2 * vader_compound +
                0.2 * textblob_score +
                0.1 * keyword_score
            )
        else:
            # Equal weights without FinBERT
            combined_score = (
                0.4 * vader_compound +
                0.4 * textblob_score +
                0.2 * keyword_score
            )
        
        # Classify sentiment
        if combined_score > 0.1:
            sentiment = 'POSITIVE'
        elif combined_score < -0.1:
            sentiment = 'NEGATIVE'
        else:
            sentiment = 'NEUTRAL'
        
        return {
            'text': text[:200],  # Return truncated text
            'sentiment': sentiment,
            'score': float(combined_score),
            'confidence': float(abs(combined_score)),
            'finbert_score': float(finbert_score),
            'vader_score': float(vader_compound),
            'textblob_score': float(textblob_score),
            'keyword_score': float(keyword_score),
            'timestamp': datetime.now().isoformat()
        }
        
    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        """
        Analyze sentiment of multiple texts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of sentiment dictionaries
        """
        logger.info(f"Analyzing sentiment for {len(texts)} texts...")
        results = []
        
        for text in texts:
            results.append(self.analyze_text(text))
            
        return results
        
    def aggregate_sentiment(self, sentiments: List[Dict], 
                          time_decay: bool = True) -> Dict:
        """
        Aggregate multiple sentiment scores into overall sentiment
        
        Args:
            sentiments: List of sentiment dictionaries
            time_decay: Whether to apply time-based decay to older sentiments
            
        Returns:
            Aggregated sentiment dictionary
        """
        if not sentiments:
            return self._empty_sentiment()
        
        scores = []
        weights = []
        
        for i, sent in enumerate(sentiments):
            score = sent.get('score', 0.0)
            
            # Calculate weight with time decay
            if time_decay:
                # More recent news gets higher weight
                decay_factor = np.exp(-0.1 * i)  # Exponential decay
                weight = decay_factor * sent.get('confidence', 0.5)
            else:
                weight = sent.get('confidence', 0.5)
            
            scores.append(score)
            weights.append(weight)
        
        # Weighted average
        if sum(weights) > 0:
            avg_score = np.average(scores, weights=weights)
        else:
            avg_score = np.mean(scores)
        
        # Count sentiments
        positive_count = sum(1 for s in sentiments if s['sentiment'] == 'POSITIVE')
        negative_count = sum(1 for s in sentiments if s['sentiment'] == 'NEGATIVE')
        neutral_count = sum(1 for s in sentiments if s['sentiment'] == 'NEUTRAL')
        
        # Overall sentiment
        if avg_score > 0.1:
            overall_sentiment = 'POSITIVE'
            signal = 'BUY'
        elif avg_score < -0.1:
            overall_sentiment = 'NEGATIVE'
            signal = 'SELL'
        else:
            overall_sentiment = 'NEUTRAL'
            signal = 'HOLD'
        
        return {
            'overall_sentiment': overall_sentiment,
            'average_score': float(avg_score),
            'confidence': float(abs(avg_score)),
            'signal': signal,
            'total_articles': len(sentiments),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'sentiment_distribution': {
                'positive': positive_count / len(sentiments),
                'negative': negative_count / len(sentiments),
                'neutral': neutral_count / len(sentiments)
            }
        }
        
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+', '', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
        
    def _keyword_sentiment(self, text: str) -> float:
        """Calculate sentiment based on financial keywords"""
        text_lower = text.lower()
        
        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        negative_count = sum(1 for word in self.negative_keywords if word in text_lower)
        
        total = positive_count + negative_count
        if total == 0:
            return 0.0
            
        return (positive_count - negative_count) / total
        
    def _empty_sentiment(self) -> Dict:
        """Return empty/neutral sentiment"""
        return {
            'text': '',
            'sentiment': 'NEUTRAL',
            'score': 0.0,
            'confidence': 0.0,
            'finbert_score': 0.0,
            'vader_score': 0.0,
            'textblob_score': 0.0,
            'keyword_score': 0.0,
            'timestamp': datetime.now().isoformat()
        }


class NewsDataCollector:
    """
    Collects financial news from various sources
    Supports RSS feeds, news APIs, and web scraping
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize news collector
        
        Args:
            api_key: API key for news services (e.g., NewsAPI)
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def fetch_news(self, symbol: str, days: int = 1, sources: List[str] = None) -> List[Dict]:
        """
        Fetch news for a stock symbol
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'TCS')
            days: Number of days of news to fetch
            sources: List of news sources to query
            
        Returns:
            List of news articles
        """
        logger.info(f"Fetching news for {symbol} from last {days} days")
        
        news_items = []
        
        # Fetch from multiple sources
        if sources is None:
            sources = ['newsapi', 'rss', 'web']
        
        if 'newsapi' in sources and self.api_key:
            news_items.extend(self._fetch_from_newsapi(symbol, days))
        
        if 'rss' in sources:
            news_items.extend(self._fetch_from_rss(symbol))
        
        if 'web' in sources:
            news_items.extend(self._fetch_from_web(symbol))
        
        # Sort by timestamp (most recent first)
        news_items.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        logger.info(f"Collected {len(news_items)} news articles for {symbol}")
        
        return news_items
        
    def _fetch_from_newsapi(self, symbol: str, days: int) -> List[Dict]:
        """Fetch news from NewsAPI"""
        if not self.api_key:
            return []
        
        try:
            from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            url = 'https://newsapi.org/v2/everything'
            params = {
                'q': symbol,
                'from': from_date,
                'sortBy': 'publishedAt',
                'apiKey': self.api_key,
                'language': 'en'
            }
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            articles = []
            
            for article in data.get('articles', []):
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'content': article.get('content', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', 'NewsAPI'),
                    'timestamp': article.get('publishedAt', ''),
                    'author': article.get('author', 'Unknown')
                })
            
            return articles
            
        except Exception as e:
            logger.error(f"Error fetching from NewsAPI: {e}")
            return []
            
    def _fetch_from_rss(self, symbol: str) -> List[Dict]:
        """Fetch news from RSS feeds"""
        # Common financial RSS feeds
        rss_feeds = [
            f'https://www.moneycontrol.com/rss/marketreports.xml',
            f'https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms'
        ]
        
        articles = []
        
        for feed_url in rss_feeds:
            try:
                response = self.session.get(feed_url, timeout=10)
                soup = BeautifulSoup(response.content, 'xml')
                
                items = soup.find_all('item')[:10]  # Get latest 10
                
                for item in items:
                    title = item.find('title').text if item.find('title') else ''
                    
                    # Check if symbol is mentioned
                    if symbol.upper() in title.upper():
                        articles.append({
                            'title': title,
                            'description': item.find('description').text if item.find('description') else '',
                            'url': item.find('link').text if item.find('link') else '',
                            'source': 'RSS Feed',
                            'timestamp': item.find('pubDate').text if item.find('pubDate') else '',
                            'author': 'RSS'
                        })
                        
            except Exception as e:
                logger.debug(f"Error fetching RSS feed {feed_url}: {e}")
                continue
        
        return articles
        
    def _fetch_from_web(self, symbol: str) -> List[Dict]:
        """Fetch news from web sources (example implementation)"""
        articles = []
        
        # Example: Fetch from MoneyControl (simplified)
        try:
            search_query = symbol.replace('.', '-').lower()
            url = f'https://www.moneycontrol.com/news/tags/{search_query}.html'
            
            response = self.session.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # This is a simplified example - actual implementation would need
            # proper CSS selectors for the specific website
            news_items = soup.find_all('li', class_='clearfix', limit=5)
            
            for item in news_items:
                try:
                    title_elem = item.find('h2')
                    if title_elem:
                        articles.append({
                            'title': title_elem.text.strip(),
                            'description': '',
                            'url': title_elem.find('a')['href'] if title_elem.find('a') else '',
                            'source': 'MoneyControl',
                            'timestamp': datetime.now().isoformat(),
                            'author': 'Web'
                        })
                except:
                    continue
                    
        except Exception as e:
            logger.debug(f"Error fetching from web: {e}")
        
        return articles


class SentimentTradingSignal:
    """
    Generate trading signals based on sentiment analysis
    Combines news sentiment with technical indicators
    """
    
    def __init__(self):
        """Initialize sentiment signal generator"""
        self.analyzer = FinancialSentimentAnalyzer(use_finbert=True)
        self.news_collector = NewsDataCollector()
        
    def generate_signal(self, symbol: str, price_data: pd.DataFrame = None,
                       news_days: int = 1) -> Dict:
        """
        Generate trading signal based on sentiment
        
        Args:
            symbol: Stock symbol
            price_data: Optional price data for technical confirmation
            news_days: Days of news to analyze
            
        Returns:
            Trading signal dictionary
        """
        logger.info(f"Generating sentiment signal for {symbol}")
        
        # Collect news
        news_items = self.news_collector.fetch_news(symbol, days=news_days)
        
        if not news_items:
            logger.warning(f"No news found for {symbol}")
            return {
                'symbol': symbol,
                'signal': 'HOLD',
                'sentiment': 'NEUTRAL',
                'confidence': 0.0,
                'news_count': 0,
                'reason': 'No news available'
            }
        
        # Analyze sentiment for each article
        sentiments = []
        for article in news_items:
            # Analyze title and description combined
            text = f"{article['title']} {article.get('description', '')}"
            sentiment = self.analyzer.analyze_text(text)
            sentiment['source'] = article.get('source', 'Unknown')
            sentiments.append(sentiment)
        
        # Aggregate sentiments
        agg_sentiment = self.analyzer.aggregate_sentiment(sentiments, time_decay=True)
        
        # Generate signal
        signal = agg_sentiment['signal']
        confidence = agg_sentiment['confidence']
        
        # Adjust confidence based on news volume
        news_volume_factor = min(len(news_items) / 10.0, 1.0)  # More news = more reliable
        adjusted_confidence = confidence * (0.5 + 0.5 * news_volume_factor)
        
        # Add technical confirmation if price data available
        if price_data is not None and len(price_data) > 0:
            technical_signal = self._get_technical_confirmation(price_data)
            
            # Confirm or contradict sentiment
            if technical_signal == signal:
                adjusted_confidence *= 1.2  # Boost confidence
                reason = f"Sentiment and technical analysis agree: {signal}"
            else:
                adjusted_confidence *= 0.7  # Reduce confidence
                reason = f"Mixed signals: Sentiment={signal}, Technical={technical_signal}"
        else:
            reason = f"Based on {len(news_items)} news articles"
        
        return {
            'symbol': symbol,
            'signal': signal,
            'sentiment': agg_sentiment['overall_sentiment'],
            'score': agg_sentiment['average_score'],
            'confidence': min(adjusted_confidence, 1.0),
            'news_count': len(news_items),
            'positive_news': agg_sentiment['positive_count'],
            'negative_news': agg_sentiment['negative_count'],
            'neutral_news': agg_sentiment['neutral_count'],
            'reason': reason,
            'timestamp': datetime.now().isoformat(),
            'top_headlines': [item['title'] for item in news_items[:3]]
        }
        
    def _get_technical_confirmation(self, df: pd.DataFrame) -> str:
        """Get simple technical confirmation signal"""
        if len(df) < 20:
            return 'HOLD'
        
        # Simple moving average crossover
        ma_short = df['Close'].rolling(5).mean().iloc[-1]
        ma_long = df['Close'].rolling(20).mean().iloc[-1]
        current_price = df['Close'].iloc[-1]
        
        if ma_short > ma_long and current_price > ma_short:
            return 'BUY'
        elif ma_short < ma_long and current_price < ma_short:
            return 'SELL'
        else:
            return 'HOLD'
