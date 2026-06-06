export interface UserProfile {
  id: string;
  name: string;
  email: string;
}

export interface AuthRegisterInput {
  name: string;
  email: string;
  password: string;
}

export interface AuthLoginInput {
  email: string;
  password: string;
}

export interface AuthTokens {
  accessToken: string;
  tokenType: "bearer";
}

