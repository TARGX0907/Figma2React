import React from 'react';
import Avatar from '../components/Avatar';
import Card from '../components/Card';
import Chip from '../components/Chip';
import './UserProfileCard.css';

const UserProfileCard = ({ 
  user = {
    name: "Marcus",
    role: "Developer",
    initials: "M",
    skills: ["Back-end"]
  },
  onSkillDelete = null
}) => {
  return (
    <Card elevation={1} className="user-profile-card">
      <Card.Header
        avatar={<Avatar initials={user.initials} size="32px" showBadge />}
        title={user.name}
        subheader={user.role}
      />
      <Card.Content>
        <div className="user-profile__bio">
          <p className="user-profile__bio-text">
            <span className="user-profile__author">{user.name}</span> • 
            <span className="user-profile__date"> 4 Feb 2022</span>
          </p>
          <p className="user-profile__description">
            Lizards are a widespread group of squamate reptiles, with over 6,000 
            species, ranging across all continents except Antarctica.
          </p>
        </div>
        <div className="user-profile__skills">
          {user.skills.map((skill, index) => (
            <Chip
              key={index}
              label={skill}
              size="medium"
              color="default"
              variant="filled"
              onDelete={onSkillDelete ? () => onSkillDelete(skill) : null}
            />
          ))}
        </div>
      </Card.Content>
    </Card>
  );
};

export default UserProfileCard;