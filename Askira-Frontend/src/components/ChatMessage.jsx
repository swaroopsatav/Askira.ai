import React, { useMemo } from 'react';
import styled from 'styled-components';

// Styled components
const MessageContainer = styled.div`
  overflow: hidden;
  word-break: break-word;
  margin: 0.5rem 0;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  max-width: 48rem;
  background-color: ${({ $isAI, $commandUsed }) => 
    $isAI 
      ? $commandUsed 
        ? 'rgba(236, 254, 255, 1)' 
        : 'rgba(240, 253, 250, 1)' 
      : '#ffffff'
  };
  border-left: 4px solid ${({ $isAI, $commandUsed }) => 
    $isAI 
      ? $commandUsed 
        ? 'rgba(34, 211, 238, 1)' 
        : 'rgba(52, 211, 153, 1)' 
      : '#e2e8f0'
  };
  box-shadow: ${({ $isAI }) => !$isAI ? '0 1px 2px 0 rgba(0, 0, 0, 0.05)' : 'none'};
`;

const SenderName = styled.span`
  display: block;
  font-weight: 600;
  font-size: 0.75rem;
  margin-bottom: 0.25rem;
  color: #94a3b8;
`;

const MessageContent = styled.div`
  font-size: 0.95rem;
  line-height: 1.5;
  
  table {
    margin: 0.5rem 0;
    width: 100%;
    border-collapse: collapse;
  }
  
  th, td {
    padding: 0.5rem 1rem;
    text-align: left;
    border: 1px solid #e2e8f0;
  }
  
  .clean-table {
    background: #fff;
    border-radius: 6px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }
  
  .code-block {
    background-color: #f8f9fa;
    border-radius: 4px;
    padding: 0.75rem;
    margin: 0.5rem 0;
    overflow-x: auto;
    font-family: monospace;
    font-size: 0.9rem;
    line-height: 1.4;
  }
  
  pre {
    margin: 0;
    white-space: pre-wrap;
  }
  
  code {
    font-family: 'Courier New', Courier, monospace;
  }
  
  @media (max-width: 640px) {
    font-size: 0.9rem;
    
    .code-block {
      font-size: 0.85rem;
      padding: 0.5rem;
    }
  }
`;

// Utility function to strip markdown and conversational formatting
function stripMarkdown(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '$1') // bold
    .replace(/\*(.*?)\*/g, '$1')     // italic
    .replace(/`([^`]*)`/g, '$1')     // inline code
    .replace(/^- /gm, '')            // leading dash for lists
    .replace(/^\* /gm, '')           // leading asterisk for lists
    .replace(/> /g, '')              // blockquotes
    .replace(/\r\n/g, '\n')        // normalize newlines
    .trim();
}

// Render paragraphs for human-readable output
const renderParagraphs = (msg) => {
  return stripMarkdown(msg)
    .split(/\n{2,}/) // split by double newlines (paragraphs)
    .map((para, idx) =>
      <p key={idx} style={{marginBottom: '0.5em', whiteSpace: 'pre-line'}}>{para.trim()}</p>
    );
};

// Render a markdown table string as a table
const renderTable = (tableString, keyPrefix = '') => {
  // Split lines and clean each line
  const lines = tableString.split('\n')
    .map(line =>
      line
        .replace(/^\s*\|/, '') // Remove leading pipe
        .replace(/\|\s*$/, '') // Remove trailing pipe
        .replace(/\s{2,}/g, ' ') // Replace multiple spaces
        .trim()
    )
    .filter(line => line.length > 0);
  if (lines.length < 2) return null;
  const headerCells = lines[0].split('|').map(cell => stripMarkdown(cell.trim()));
  return (
    <div className="table-responsive" key={keyPrefix + '-table'}>
      <table className="table table-bordered table-sm clean-table">
        <thead>
          <tr>
            {headerCells.map((cell, idx) => <th key={idx}>{cell}</th>)}
          </tr>
        </thead>
        <tbody>
          {lines.slice(2).map((line, idx) => {
            const cells = line.split('|').map(cell => stripMarkdown(cell.trim()));
            if (cells.length !== headerCells.length) return null;
            return (
              <tr key={idx}>
                {cells.map((cell, cidx) => <td key={cidx}>{cell}</td>)}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
};

// Split message into blocks: tables and non-tables
function splitMessageBlocks(msg) {
  // Regex to match markdown tables (at least 2 rows, header and separator)
  const tableRegex = /((?:^\s*\|.*\n)+^\s*\|?\s*[-:]+[-| :]*\n(?:^\s*\|.*\n?)+)/gm;
  let blocks = [];
  let lastIndex = 0;
  let match;
  while ((match = tableRegex.exec(msg)) !== null) {
    if (match.index > lastIndex) {
      // Text before the table
      blocks.push({ type: 'text', content: msg.slice(lastIndex, match.index) });
    }
    blocks.push({ type: 'table', content: match[0] });
    lastIndex = tableRegex.lastIndex;
  }
  if (lastIndex < msg.length) {
    blocks.push({ type: 'text', content: msg.slice(lastIndex) });
  }
  return blocks;
}

const ChatMessage = React.memo(({ message, sender, commandUsed = false }) => {
  const isAI = sender === 'model';
  
  // Memoize the processed message to avoid unnecessary re-renders
  const processedContent = useMemo(() => {
    const processMessage = (msg) => {
      // Handle empty or invalid messages
      if (!msg || typeof msg !== 'string') return null;
      
      // Check for code blocks first
      if (msg.includes('```')) {
        return msg.split('```').map((part, index) => {
          if (index % 2 === 1) {
            return (
              <pre key={`code-${index}`} className="code-block">
                <code>{part}</code>
              </pre>
            );
          }
          // For non-code, process as mixed content
          return part ? <span key={`text-${index}`}>{processMessage(part)}</span> : null;
        });
      }
      
      // Split into blocks (tables and text)
      const blocks = splitMessageBlocks(msg);
      return blocks.map((block, idx) => {
        if (!block) return null;
        if (block.type === 'table') {
          return renderTable(block.content, `block-${idx}`);
        } else if (block.type === 'text' && block.content) {
          return (
            <React.Fragment key={`block-${idx}`}>
              {renderParagraphs(block.content)}
            </React.Fragment>
          );
        }
        return null;
      });
    };

    return processMessage(message);
  }, [message]);

  return (
    <MessageContainer 
      $isAI={isAI} 
      $commandUsed={commandUsed} // Using $ prefix to indicate transient prop
    >
      <SenderName>{isAI ? 'Askira' : 'You'}</SenderName>
      <MessageContent>
        {processedContent}
      </MessageContent>
    </MessageContainer>
  );
});

// Add display name for better debugging
ChatMessage.displayName = 'ChatMessage';

export default ChatMessage; 