import React from 'react';
import '../styles/Button.css';

const Button = ({ 
  children,
  variant = 'contained',
  color = 'primary',
  size = 'medium',
  disabled = false,
  startIcon,
  endIcon,
  onClick,
  type = 'button',
  fullWidth = false,
  className = '',
  ...props
}) => {
  const baseClass = 'button';
  const classes = [
    baseClass,
    `${baseClass}--${variant}`,
    `${baseClass}--${color}`,
    `${baseClass}--${size}`,
    disabled && `${baseClass}--disabled`,
    fullWidth && `${baseClass}--full-width`,
    className
  ].filter(Boolean).join(' ');

  return (
    <button
      className={classes}
      onClick={onClick}
      disabled={disabled}
      type={type}
      {...props}
    >
      {startIcon && <span className="button__icon button__icon--start">{startIcon}</span>}
      <span className="button__label">{children}</span>
      {endIcon && <span className="button__icon button__icon--end">{endIcon}</span>}
    </button>
  );
};

export default Button;